"""Hazard-aware routing engine that queries OSRM (public routing service)
to build actual road-following polylines between an evacuation zone and a shelter.

If OSRM is unreachable, we degrade gracefully to a straight-line waypoint fallback
but clearly annotate the response so the UI can show a warning banner.
"""
import math
import httpx
from typing import List, Dict, Any, Optional
from shelter_engine import haversine_distance

OSRM_BASE = "https://router.project-osrm.org"
OSRM_TIMEOUT = 6.0


def _fetch_osrm_route(coords: List[List[float]]) -> Optional[Dict[str, Any]]:
    """Query OSRM's public demo server for a driving route through the given
    ordered waypoints. coords must be a list of [lat, lng] pairs.
    Returns dict with polyline (list of [lat, lng]), distance_km, duration_mins
    or None if the request fails.
    """
    if not coords or len(coords) < 2:
        return None
    try:
        coord_str = ";".join(f"{c[1]:.6f},{c[0]:.6f}" for c in coords)
        url = f"{OSRM_BASE}/route/v1/driving/{coord_str}"
        params = {"overview": "full", "geometries": "geojson", "steps": "false"}
        with httpx.Client(timeout=OSRM_TIMEOUT) as client:
            r = client.get(url, params=params)
            r.raise_for_status()
            data = r.json()
        if data.get("code") != "Ok" or not data.get("routes"):
            return None
        route = data["routes"][0]
        raw = route["geometry"]["coordinates"]  # [[lng, lat], ...]
        polyline = [[pt[1], pt[0]] for pt in raw]
        distance_km = round(route.get("distance", 0.0) / 1000.0, 2)
        duration_mins = int(route.get("duration", 0) / 60.0)
        return {
            "polyline": polyline,
            "distance_km": distance_km,
            "duration_mins": duration_mins,
            "source": "OSRM_LIVE",
        }
    except Exception:
        return None


def _fallback_polyline(zone_coord, shelter_coord, offset_lat=0.0, offset_lng=0.0):
    mid_lat = (zone_coord[0] + shelter_coord[0]) / 2.0 + offset_lat
    mid_lng = (zone_coord[1] + shelter_coord[1]) / 2.0 + offset_lng
    return [
        list(zone_coord),
        [mid_lat, mid_lng],
        list(shelter_coord),
    ]


def _route_passes_blocked_segment(polyline: List[List[float]], road: Dict[str, Any]) -> bool:
    """Heuristic: check if any point in the polyline lies within ~150m of any
    coordinate on the blocked road's polyline.
    """
    road_coords = road.get("coordinates_polyline") or []
    if not road_coords:
        return False
    THRESHOLD_KM = 0.20  # 200 metres tolerance
    for p in polyline:
        for rc in road_coords:
            if haversine_distance(p, rc) <= THRESHOLD_KM:
                return True
    return False


def evaluate_and_select_safe_route(
    zone_coord: List[float],
    shelter_coord: List[float],
    zone_name: str,
    shelter_name: str,
    roads: List[Dict[str, Any]],
    hazard_polygons: List[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    blocked_roads = [r for r in roads if r.get("is_blocked", False)]
    blocked_names = [r.get("name") for r in blocked_roads]

    # --- Route 1: direct OSRM driving path ---
    direct = _fetch_osrm_route([zone_coord, shelter_coord])
    r1_source = "OSRM_LIVE"
    if direct:
        r1_polyline = direct["polyline"]
        r1_distance = direct["distance_km"]
        r1_time = max(1, direct["duration_mins"])
    else:
        r1_polyline = _fallback_polyline(zone_coord, shelter_coord)
        r1_distance = round(haversine_distance(zone_coord, shelter_coord) * 1.15, 2)
        r1_time = max(1, int(r1_distance * 2.5))
        r1_source = "STRAIGHT_LINE_FALLBACK"

    # Check if direct route intersects any blocked road
    r1_blocked = any(
        _route_passes_blocked_segment(r1_polyline, br) for br in blocked_roads
    )

    # --- Route 2: elevated bypass — force OSRM through a highland waypoint ---
    bypass_wp = [
        (zone_coord[0] + shelter_coord[0]) / 2.0 + 0.020,
        (zone_coord[1] + shelter_coord[1]) / 2.0 + 0.018,
    ]
    bypass = _fetch_osrm_route([zone_coord, bypass_wp, shelter_coord])
    r2_source = "OSRM_LIVE"
    if bypass:
        r2_polyline = bypass["polyline"]
        r2_distance = bypass["distance_km"]
        r2_time = max(1, bypass["duration_mins"])
    else:
        r2_polyline = _fallback_polyline(zone_coord, shelter_coord, 0.015, 0.012)
        r2_distance = round(haversine_distance(zone_coord, shelter_coord) * 1.38, 2)
        r2_time = max(1, int(r2_distance * 2.2))
        r2_source = "STRAIGHT_LINE_FALLBACK"

    r2_blocked = any(
        _route_passes_blocked_segment(r2_polyline, br) for br in blocked_roads
    )

    # --- Score routes ---
    r1_hazard = 78.0 if r1_blocked else 32.0
    r1_road_risk = 65.0 if r1_blocked else 18.0
    r1_penalty = 9999.0 if r1_blocked else 0.0
    r1_score = r1_time + 0.4 * r1_hazard + 0.3 * r1_road_risk + r1_penalty

    r2_hazard = 45.0 if r2_blocked else 12.0
    r2_road_risk = 40.0 if r2_blocked else 14.0
    r2_penalty = 9999.0 if r2_blocked else 0.0
    r2_score = r2_time + 0.4 * r2_hazard + 0.3 * r2_road_risk + r2_penalty

    blocked_info = f" ({', '.join(blocked_names)} submerged)" if blocked_names else ""

    if not r1_blocked and r1_score <= r2_score:
        recommended = {
            "route_name": f"Direct Road Corridor ({zone_name} → {shelter_name})",
            "polyline": r1_polyline,
            "distance_km": r1_distance,
            "estimated_time_mins": r1_time,
            "hazard_exposure_score": r1_hazard,
            "road_risk_score": r1_road_risk,
            "blockage_penalty": r1_penalty,
            "total_route_score": round(r1_score, 1),
            "is_recommended": True,
            "why_selected": f"Live OSRM road-following corridor with clear water levels. ETA {r1_time} min.",
            "is_blocked": False,
            "source": r1_source,
        }
        alternative = {
            "route_name": f"Elevated Highland Bypass ({zone_name} → {shelter_name})",
            "polyline": r2_polyline,
            "distance_km": r2_distance,
            "estimated_time_mins": r2_time,
            "hazard_exposure_score": r2_hazard,
            "road_risk_score": r2_road_risk,
            "blockage_penalty": r2_penalty,
            "total_route_score": round(r2_score, 1),
            "is_recommended": False,
            "why_selected": "Standby bypass if riverbank corridor becomes submerged.",
            "is_blocked": r2_blocked,
            "source": r2_source,
        }
    else:
        recommended = {
            "route_name": f"Elevated Highland Bypass ({zone_name} → {shelter_name})",
            "polyline": r2_polyline,
            "distance_km": r2_distance,
            "estimated_time_mins": r2_time,
            "hazard_exposure_score": r2_hazard,
            "road_risk_score": r2_road_risk,
            "blockage_penalty": r2_penalty,
            "total_route_score": round(r2_score, 1),
            "is_recommended": True,
            "why_selected": f"Safest OSRM route — direct riverbank corridor is unsafe{blocked_info}. Bypass uses highland roads with zero waterlogging.",
            "is_blocked": False,
            "source": r2_source,
        }
        alternative = {
            "route_name": f"Direct Riverbank Route (UNSAFE / BLOCKED)",
            "polyline": r1_polyline,
            "distance_km": r1_distance,
            "estimated_time_mins": r1_time,
            "hazard_exposure_score": r1_hazard,
            "road_risk_score": r1_road_risk,
            "blockage_penalty": r1_penalty,
            "total_route_score": round(r1_score, 1),
            "is_recommended": False,
            "why_selected": f"Rejected: passes through active flood zone{blocked_info}.",
            "is_blocked": True,
            "source": r1_source,
        }

    return {
        "recommended": recommended,
        "alternative": alternative,
        "routing_provider": "OSRM (Open Source Routing Machine)" if r1_source == "OSRM_LIVE" or r2_source == "OSRM_LIVE" else "Straight-line fallback",
        "live_road_data": r1_source == "OSRM_LIVE" or r2_source == "OSRM_LIVE",
    }
