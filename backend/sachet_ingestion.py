# backend/sachet_ingestion.py

from datetime import datetime, timezone

from event_engine import process_event
from gov_adapters import (
    gov_adapter,
    fetch_sachet_cap,
    parse_sachet_cap,
)
from geography import resolve_sachet_cap


def now_iso():
    return datetime.now(timezone.utc).isoformat()


async def ingest_sachet_alert(db, alert):
    """
    Process one SACHET RSS alert into the RAKSHA
    incident engine.

    This function:
    1. Fetches the CAP document.
    2. Parses the CAP payload.
    3. Resolves LGD district geography.
    4. Creates/updates incidents for supported districts.

    Unsupported districts are ignored safely.
    """

    cap_url = alert.get("link")

    if not cap_url:
        return {
            "action": "ignored",
            "reason": "SACHET alert has no CAP URL.",
        }

    cap_result = await fetch_sachet_cap(cap_url)

    if not cap_result.get("success"):
        return {
            "action": "error",
            "reason": "Unable to fetch CAP document.",
            "error": cap_result.get("error"),
        }

    try:
        cap = parse_sachet_cap(cap_result["xml"])
    except Exception as exc:
        return {
            "action": "error",
            "reason": "Unable to parse CAP document.",
            "error": str(exc),
        }

    geography = resolve_sachet_cap(cap)

    if not geography["supported"]:
        return {
            "action": "ignored",
            "reason": "No supported RAKSHA district found.",
            "cap_identifier": cap.get("identifier"),
            "lgd_codes": geography.get("lgd_codes", []),
            "area_description": geography.get("area_description"),
        }

    results = []

    for district in geography["districts"]:
        event = {
            "source": "NDMA_SACHET",
            "external_id": cap.get("identifier") or alert.get("external_id"),
            "event": cap.get("event") or alert.get("headline"),
            "disaster_type": cap.get("category") or alert.get("disaster_type"),
            "district": district["district"],
            "severity": cap.get("severity") or alert.get("severity"),
            "description": cap.get("headline") or alert.get("description"),
            "link": cap_url,
            "issued_time": cap.get("sent") or alert.get("issued_time"),
            "expiry_time": cap.get("expires") or alert.get("expiry_time"),
            "affected_area": cap.get("area_description") or alert.get("affected_area"),
        }

        result = await process_event(db, event)

        results.append({
            "district": district,
            "result": result,
        })

    return {
        "action": "processed",
        "cap_identifier": cap.get("identifier"),
        "district_count": len(geography["districts"]),
        "results": results,
        "processed_at": now_iso(),
    }
async def ingest_sachet_feed(db, limit: int = 15):
    """
    Fetch the live NDMA SACHET RSS feed and process
    each alert through the RAKSHA incident engine.
    """

    feed_result = gov_adapter.fetch_sachet_alerts(limit=limit)

    if not feed_result.get("is_live"):
        return {
            "action": "error",
            "reason": "Unable to fetch live SACHET feed.",
            "error": feed_result.get("error"),
        }

    results = []

    for alert in feed_result.get("alerts", []):
        result = await ingest_sachet_alert(db, alert)

        results.append({
            "alert_id": alert.get("external_id") or alert.get("id"),
            "result": result,
        })

    return {
        "action": "processed",
        "feed_count": len(feed_result.get("alerts", [])),
        "results": results,
        "processed_at": now_iso(),
    }
