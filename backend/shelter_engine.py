import math
from typing import List, Dict, Any, Optional

def haversine_distance(coord1: List[float], coord2: List[float]) -> float:
    # coord: [lat, lng]
    lat1, lon1 = coord1[0], coord1[1]
    lat2, lon2 = coord2[0], coord2[1]
    R = 6371.0 # Earth radius in km
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat / 2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return round(R * c, 2)

def allocate_shelters_for_zones(zones: List[Dict[str, Any]], shelters: List[Dict[str, Any]]) -> Dict[str, Any]:
    # Track available capacity dynamically
    shelter_map = {s["id"]: dict(s) for s in shelters}
    allocations = {}
    reallocation_logs = []
    
    # Sort zones by priority (highest risk first)
    sorted_zones = sorted(zones, key=lambda z: z.get("risk_score", 0), reverse=True)
    
    for zone in sorted_zones:
        zone_id = zone["id"]
        zone_name = zone["name"]
        zone_center = zone.get("center_coord", [10.10, 76.35])
        pop_needing_evac = int(zone.get("population", 5000) * (zone.get("risk_score", 50) / 100.0) * 0.3)
        pop_needing_evac = max(200, pop_needing_evac)
        
        candidates = []
        for s_id, s in shelter_map.items():
            if s.get("status") in ["ISOLATED", "FULL"]:
                continue
            
            dist = haversine_distance(zone_center, s.get("coordinates", [10.10, 76.35]))
            avail_cap = max(0, s.get("available_capacity", s.get("max_capacity", 1000) - s.get("current_occupancy", 0)))
            
            if avail_cap <= 0:
                continue
            
            # Score: closer is better, more available capacity is better, medical & low hazard exposure
            proximity_score = max(0.0, 100.0 - (dist * 8.0))
            cap_score = min(100.0, (avail_cap / 1500.0) * 100.0)
            medical_score = 100.0 if s.get("medical_support", False) else 40.0
            safety_score = max(0.0, 100.0 - s.get("hazard_exposure_score", 0.0))
            
            suitability = (0.35 * proximity_score) + (0.30 * cap_score) + (0.20 * safety_score) + (0.15 * medical_score)
            
            candidates.append({
                "shelter": s,
                "distance_km": dist,
                "available_cap": avail_cap,
                "suitability": round(suitability, 2)
            })
            
        candidates.sort(key=lambda c: c["suitability"], reverse=True)
        
        if candidates:
            best = candidates[0]
            chosen_shelter = best["shelter"]
            s_id = chosen_shelter["id"]
            
            # Allocate population
            allocated_count = min(pop_needing_evac, shelter_map[s_id]["available_capacity"])
            shelter_map[s_id]["current_occupancy"] += allocated_count
            shelter_map[s_id]["available_capacity"] -= allocated_count
            if shelter_map[s_id]["available_capacity"] <= 50:
                shelter_map[s_id]["status"] = "NEAR_CAPACITY"
            if shelter_map[s_id]["available_capacity"] <= 0:
                shelter_map[s_id]["status"] = "FULL"
                
            reason = f"Allocated to {chosen_shelter['name']} (Dist: {best['distance_km']}km, Suitability: {best['suitability']}/100, Remaining Cap: {shelter_map[s_id]['available_capacity']})"
            
            allocations[zone_id] = {
                "zone_id": zone_id,
                "zone_name": zone_name,
                "shelter_id": s_id,
                "shelter_name": chosen_shelter["name"],
                "distance_km": best["distance_km"],
                "allocated_population": allocated_count,
                "reason": reason
            }
            reallocation_logs.append(f"Zone '{zone_name}' → Shelter '{chosen_shelter['name']}' ({allocated_count} evacuees, {best['distance_km']}km)")
        else:
            # Fallback when all primary shelters are full
            allocations[zone_id] = {
                "zone_id": zone_id,
                "zone_name": zone_name,
                "shelter_id": None,
                "shelter_name": "EMERGENCY BUFFER / RELIEF CAMP REQUIRED",
                "distance_km": 0.0,
                "allocated_population": pop_needing_evac,
                "reason": "All local primary shelters at 100% capacity. District Collector relief overflow triggered."
            }
            reallocation_logs.append(f"CRITICAL: All local shelters full for Zone '{zone_name}'. Emergency buffer relief camp required.")

    return {
        "allocations": allocations,
        "updated_shelters": list(shelter_map.values()),
        "reallocation_logs": reallocation_logs
    }
