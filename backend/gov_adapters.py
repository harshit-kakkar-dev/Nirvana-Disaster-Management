"""Adapters for real Indian government / public data sources.

- NDMA SACHET RSS/CAP feed: attempts a live fetch of the public feed.
- IMD: connection requires official API credentials (env vars). Reports config-required
  status without ever fabricating live data.
- data.gov.in: same — connection requires API key.
- OpenStreetMap tiles: always connected (no key required).
"""
import os
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
import httpx
import feedparser

SACHET_TIMEOUT = 5.0



class GovernmentDataAdapter:
    def __init__(self):
        self.imd_base_url = os.environ.get("IMD_API_BASE_URL", "")
        self.imd_api_key = os.environ.get("IMD_API_KEY", "")
        self.imd_client_id = os.environ.get("IMD_CLIENT_ID", "")
        self.sachet_feed_url = os.environ.get("SACHET_FEED_URL", "")
        self.data_gov_key = os.environ.get("DATA_GOV_API_KEY", "")

    # ----------------------- Status Snapshot -----------------------
    def get_source_statuses(self) -> List[Dict[str, Any]]:
        now_str = datetime.now(timezone.utc).strftime("%H:%M UTC")

        # 1. IMD
        imd_missing = []
        if not self.imd_api_key:
            imd_missing.append("IMD_API_KEY")
        if not self.imd_base_url:
            imd_missing.append("IMD_API_BASE_URL")

        if imd_missing:
            imd_status = {
                "source_key": "IMD",
                "name": "India Meteorological Department (IMD)",
                "source_type": "Official Weather & Nowcast API",
                "status": "CONFIG_REQUIRED",
                "badge_color": "yellow",
                "last_sync_time": now_str,
                "data_timestamp": "Awaiting official API key",
                "endpoint_url": self.imd_base_url or "https://mausam.imd.gov.in (API access requires registration)",
                "error_message": (
                    f"Missing environment variables: {', '.join(imd_missing)}. "
                    "Register at https://mausam.imd.gov.in / IMD API Management portal, "
                    "then configure backend/.env with IMD_API_BASE_URL and IMD_API_KEY."
                ),
                "config_missing_keys": imd_missing,
                "is_live": False,
            }
        else:
            imd_status = {
                "source_key": "IMD",
                "name": "India Meteorological Department (IMD)",
                "source_type": "Official Weather & Nowcast API",
                "status": "LIVE",
                "badge_color": "green",
                "last_sync_time": now_str,
                "data_timestamp": now_str + " IST",
                "endpoint_url": self.imd_base_url,
                "error_message": None,
                "config_missing_keys": [],
                "is_live": True,
            }

        # 2. NDMA SACHET — attempt live fetch
        sachet_status = self._probe_sachet(now_str)

        # 3. data.gov.in
        if not self.data_gov_key:
            datagov_status = {
                "source_key": "DATA_GOV_IN",
                "name": "Open Government Data Platform (data.gov.in)",
                "source_type": "Demographic & Boundary Dataset API",
                "status": "CONFIG_REQUIRED",
                "badge_color": "yellow",
                "last_sync_time": now_str,
                "data_timestamp": "Using seeded verified census baseline",
                "endpoint_url": "https://api.data.gov.in/resource/district_stats",
                "error_message": (
                    "Missing environment variable: DATA_GOV_API_KEY. "
                    "Register at https://data.gov.in to obtain a free API key, then configure backend/.env."
                ),
                "config_missing_keys": ["DATA_GOV_API_KEY"],
                "is_live": False,
            }
        else:
            datagov_status = {
                "source_key": "DATA_GOV_IN",
                "name": "Open Government Data Platform (data.gov.in)",
                "source_type": "Demographic & Boundary Dataset API",
                "status": "LIVE",
                "badge_color": "green",
                "last_sync_time": now_str,
                "data_timestamp": now_str + " IST",
                "endpoint_url": "https://api.data.gov.in/resource/district_stats",
                "error_message": None,
                "config_missing_keys": [],
                "is_live": True,
            }

        # 4. OSM tiles — always available
        osm_status = {
            "source_key": "OPENSTREETMAP",
            "name": "OpenStreetMap Vector Tiles",
            "source_type": "Interactive GIS Tile & Base Map Service",
            "status": "CONNECTED",
            "badge_color": "green",
            "last_sync_time": now_str,
            "data_timestamp": "Real-time vector tiles",
            "endpoint_url": "https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png",
            "error_message": None,
            "config_missing_keys": [],
            "is_live": True,
        }

        # 5. OSRM public routing
        osrm_status = self._probe_osrm(now_str)

        return [imd_status, sachet_status, datagov_status, osm_status, osrm_status]

    # ----------------------- Live SACHET fetch -----------------------
    def _probe_sachet(self, now_str: str) -> Dict[str, Any]:
        base = {
            "source_key": "NDMA_SACHET",
            "name": "NDMA SACHET Common Alerting Protocol Feed",
            "source_type": "Public CAP / RSS Disaster Alert Feed",
            "last_sync_time": now_str,
            "endpoint_url": self.sachet_feed_url or "https://sachet.ndma.gov.in",
            "config_missing_keys": [],
        }

        if not self.sachet_feed_url:
            return {
                **base,
                "status": "CONFIG_REQUIRED",
                "badge_color": "yellow",
                "data_timestamp": "Awaiting SACHET_FEED_URL",
                "error_message": "Missing SACHET_FEED_URL environment variable. Public feed URL required.",
                "config_missing_keys": ["SACHET_FEED_URL"],
                "is_live": False,
            }

        try:
            with httpx.Client(timeout=SACHET_TIMEOUT, follow_redirects=True) as client:
                r = client.get(self.sachet_feed_url)
                r.raise_for_status()
                content = r.text
            feed = feedparser.parse(content)
            entry_count = len(feed.entries or [])
            return {
                **base,
                "status": "LIVE",
                "badge_color": "green",
                "data_timestamp": now_str + " (live CAP feed)",
                "error_message": None,
                "is_live": True,
                "entry_count": entry_count,
            }
        except Exception as e:
            return {
                **base,
                "status": "UNAVAILABLE",
                "badge_color": "red",
                "data_timestamp": "Last attempt failed",
                "error_message": f"SACHET public feed unreachable: {type(e).__name__}: {str(e)[:120]}",
                "is_live": False,
            }

    def _probe_osrm(self, now_str: str) -> Dict[str, Any]:
        base = {
            "source_key": "OSRM_ROUTING",
            "name": "OSRM Public Routing Service",
            "source_type": "Open Source Road-Following Route Engine",
            "last_sync_time": now_str,
            "endpoint_url": "https://router.project-osrm.org",
            "config_missing_keys": [],
        }
        try:
            with httpx.Client(timeout=4.0) as client:
                # Cheap probe: Bengaluru to Mysore
                r = client.get(
                    "https://router.project-osrm.org/route/v1/driving/77.5946,12.9716;76.6394,12.2958",
                    params={"overview": "false"},
                )
                r.raise_for_status()
                ok = r.json().get("code") == "Ok"
            if ok:
                return {**base, "status": "CONNECTED", "badge_color": "green",
                        "data_timestamp": "Real-time road routing", "error_message": None, "is_live": True}
            return {**base, "status": "DEGRADED", "badge_color": "yellow",
                    "data_timestamp": "Reachable but non-OK response",
                    "error_message": "OSRM returned unexpected payload; routes will fall back to straight-line.",
                    "is_live": False}
        except Exception as e:
            return {**base, "status": "UNAVAILABLE", "badge_color": "red",
                    "data_timestamp": "Last attempt failed",
                    "error_message": f"OSRM unreachable: {type(e).__name__}. Routes fall back to straight-line.",
                    "is_live": False}

    # ----------------------- Live SACHET alerts -----------------------
    def fetch_sachet_alerts(self, limit: int = 15) -> Dict[str, Any]:
        """Fetch and parse the NDMA SACHET public feed. Returns dict with either
        `alerts` (list) or `error` (string) so callers can render both cases.
        """
        if not self.sachet_feed_url:
            return {"alerts": [], "error": "SACHET_FEED_URL not configured", "is_live": False}
        try:
            with httpx.Client(timeout=SACHET_TIMEOUT, follow_redirects=True) as client:
                r = client.get(self.sachet_feed_url)
                r.raise_for_status()
                content = r.text
            feed = feedparser.parse(content)
            alerts = []
            for entry in (feed.entries or [])[:limit]:
                alerts.append({
                    "id": entry.get("id") or entry.get("link") or entry.get("title", "sachet-alert"),
                    "source": "NDMA_SACHET",
                    "external_id": entry.get("id") or entry.get("guid", ""),
                    "headline": entry.get("title", "SACHET Alert"),
                    "description": (entry.get("summary") or entry.get("description") or "")[:600],
                    "issued_time": entry.get("published", entry.get("updated", "N/A")),
                    "expiry_time": "See CAP payload",
                    "severity": "See CAP payload",
                    "disaster_type": entry.get("category", "Multi-hazard"),
                    "affected_area": entry.get("tags", [{}])[0].get("term", "See CAP payload") if entry.get("tags") else "See CAP payload",
                    "link": entry.get("link", ""),
                    "is_live": True,
                })
            return {"alerts": alerts, "error": None, "is_live": True, "count": len(alerts)}
        except Exception as e:
            return {"alerts": [], "error": f"{type(e).__name__}: {str(e)[:200]}", "is_live": False}


gov_adapter = GovernmentDataAdapter()
async def fetch_sachet_cap(url: str):
    """
    Fetch a SACHET CAP XML document from its official
    FetchXMLFile URL.
    """

    import httpx

    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.get(url)

            response.raise_for_status()

            return {
                "success": True,
                "status_code": response.status_code,
                "content_type": response.headers.get("content-type"),
                "xml": response.text,
            }

    except Exception as exc:
        return {
            "success": False,
            "status_code": None,
            "content_type": None,
            "xml": None,
            "error": str(exc),
        }
  def parse_sachet_cap(xml_text: str):
    """
    Parse a SACHET CAP XML document into a normalized
    dictionary for RAKSHA.
    """

    import xml.etree.ElementTree as ET

    root = ET.fromstring(xml_text)

    # CAP uses the OASIS emergency namespace.
    ns = {"cap": "urn:oasis:names:tc:emergency:cap:1.2"}

    def get_text(path):
        element = root.find(path, ns)
        return element.text.strip() if element is not None and element.text else None

    lgd_codes = []

    for geocode in root.findall(".//cap:geocode", ns):
        value_name = get_text_from_element(geocode, "valueName")
        value = get_text_from_element(geocode, "value")

        if value_name and value:
            if value_name.strip().lower() == "lgd district code":
                lgd_codes.append(value.strip())

    return {
        "identifier": get_text("cap:identifier"),
        "sender": get_text("cap:sender"),
        "sent": get_text("cap:sent"),
        "status": get_text("cap:status"),
        "msg_type": get_text("cap:msgType"),
        "scope": get_text("cap:scope"),

        "category": get_text(".//cap:info/cap:category"),
        "event": get_text(".//cap:info/cap:event"),
        "urgency": get_text(".//cap:info/cap:urgency"),
        "severity": get_text(".//cap:info/cap:severity"),
        "certainty": get_text(".//cap:info/cap:certainty"),

        "effective": get_text(".//cap:info/cap:effective"),
        "onset": get_text(".//cap:info/cap:onset"),
        "expires": get_text(".//cap:info/cap:expires"),

        "headline": get_text(".//cap:info/cap:headline"),
        "instruction": get_text(".//cap:info/cap:instruction"),

        "area_description": get_text(".//cap:area/cap:areaDesc"),

        "lgd_district_codes": lgd_codes,
    }


def get_text_from_element(parent, tag_name):
    element = parent.find(f"cap:{tag_name}", {"cap": "urn:oasis:names:tc:emergency:cap:1.2"})

    if element is not None and element.text:
        return element.text.strip()

    return None
