from datetime import datetime, timezone
from pymongo import ReturnDocument

ACTIVE_STATUSES = {"ACTIVE", "MONITORING"}



def now_iso():
    return datetime.now(timezone.utc).isoformat()


def normalize_alert(alert):
    """
    Convert an incoming government/field alert into
    the common RAKSHA event format.
    """

    source = alert.get("source", "UNKNOWN")

    source_id = str(
        alert.get("external_id")
        or alert.get("id")
        or alert.get("alert_id")
        or alert.get("identifier")
        or ""
    )

    name = (
        alert.get("event")
        or alert.get("event_type")
        or alert.get("title")
        or alert.get("headline")
        or "Unknown Disaster Event"
    )

    disaster_type = (
        alert.get("disaster_type")
        or alert.get("category")
        or alert.get("event_type")
        or "OTHER"
    )

    district = (
        alert.get("district")
        or alert.get("district_name")
        or None
    )

    severity = (
        alert.get("severity")
        or alert.get("urgency")
        or "Unknown"
    )

    description = (
        alert.get("description")
        or alert.get("headline")
        or ""
    )

    return {
        "source": source,
        "source_id": source_id,
        "name": name,
        "disaster_type": disaster_type,
        "district": district,
        "severity": severity,
        "description": description,
        "source_url": alert.get("link"),
        "issued_time": alert.get("issued_time"),
        "expiry_time": alert.get("expiry_time"),
        "affected_area": alert.get("affected_area"),
        "received_at": now_iso(),
    }


async def process_event(db, alert):
    """
    Create or update a RAKSHA incident from an incoming event.

    Returns:
        {
            "action": "created" | "updated" | "ignored",
            "incident": {...}
        }
    """

    event = normalize_alert(alert)

    source_id = event["source_id"]

    # Do not create an operational incident when
    # the incoming alert has no reliable district.
    if not event["district"]:
        return {
            "action": "ignored",
            "reason": "No validated district in incoming alert.",
            "event": event
        }
    # Do not create duplicate incidents when the same
    # source alert is received again.
    if source_id:
        existing = await db.incidents.find_one(
            {
                "source_alert_ids": source_id,
                "district": event["district"],
                "status": {"$in": list(ACTIVE_STATUSES)}
            },
            {"_id": 0}
        )

        if existing:
            updated = await db.incidents.find_one_and_update(
                {"id": existing["id"]},
                {
                    "$set": {
                        "name": event["name"],
                        "disaster_type": event["disaster_type"],
                        "district": event["district"],
                        "severity": event["severity"],
                        "description": event["description"],
                        "last_updated": event["received_at"],
                    }
                },
                return_document=ReturnDocument.AFTER,
                projection={"_id": 0}
            )

            return {
                "action": "updated",
                "incident": updated
            }

    # Try to correlate the event with an existing active
    # incident in the same district and disaster type.
    existing = await db.incidents.find_one(
        {
            "district": event["district"],
            "disaster_type": event["disaster_type"],
            "status": {"$in": list(ACTIVE_STATUSES)}
        },
        {"_id": 0}
    )

    if existing:
        update = {
            "$set": {
                "name": event["name"],
                "severity": event["severity"],
                "description": event["description"],
                "last_updated": event["received_at"],
            }
        }

        if source_id:
            update["$addToSet"] = {
                "source_alert_ids": source_id
            }

        updated = await db.incidents.find_one_and_update(
            {"id": existing["id"]},
            update,
            return_document=ReturnDocument.AFTER,
            projection={"_id": 0}
        )

        return {
            "action": "updated",
            "incident": updated
        }

    # No matching incident → create a new one.
    incident_count = await db.incidents.count_documents({})

    incident = {
        "id": f"INC-{datetime.now(timezone.utc).strftime('%Y%m%d')}-{incident_count + 1:04d}",
        "incident_code": f"INC-{datetime.now(timezone.utc).strftime('%Y%m%d')}-{incident_count + 1:04d}",
        "name": event["name"],
        "disaster_type": event["disaster_type"],
        "status": "ACTIVE",
        "severity": event["severity"],
        "district": event["district"],
        "affected_area": None,
        "affected_zone_ids": [],
        "source_alert_ids": [source_id] if source_id else [],
        "start_time": event["received_at"],
        "last_updated": event["received_at"],
        "resolved_at": None,
        "confidence": 1.0,
        "description": event["description"],
    }

    await db.incidents.insert_one(incident)
    
    incident.pop("_id", None)
    
    return {
        "action": "created",
        "incident": incident
    }
