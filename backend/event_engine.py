from datetime import datetime, timezone
from pymongo import ReturnDocument
from shelter_engine import allocate_shelters_for_zones
from routing_engine import evaluate_and_select_safe_route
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

async def update_incident_zone_risk(db, incident):
    """
    Apply an active incident to matching zones and recalculate
    their risk using the existing Dynamic Risk Engine.
    """

    from risk_engine import calculate_zone_risk

    if incident.get("status") not in {"ACTIVE", "MONITORING"}:
        return []

    district = incident.get("district")
    disaster_type = str(
        incident.get("disaster_type", "")
    ).upper()

    if not district:
        return []

    zones = await db.zones.find(
        {"district": district},
        {"_id": 0}
    ).to_list(100)

    updated_zones = []

    for zone in zones:
        zone_update = {}

        if disaster_type == "FLOOD":
            current_depth = float(
                zone.get("flood_depth_m", 0) or 0
            )

            zone_update["flood_depth_m"] = max(
                current_depth,
                0.5
            )

        elif disaster_type in {
            "STORM",
            "CYCLONE",
            "HEAVY_RAIN",
            "RAINFALL",
        }:
            current_rainfall = float(
                zone.get("rainfall_mm", 0) or 0
            )

            zone_update["rainfall_mm"] = max(
                current_rainfall,
                100.0
            )

        if not zone_update:
            continue

        # Recalculate using the existing RAKSHA risk engine.
        recalculation_zone = {
            **zone,
            **zone_update,
        }

        risk, tier, breakdown = calculate_zone_risk(
            recalculation_zone
        )

        await db.zones.update_one(
            {"id": zone["id"]},
            {
                "$set": {
                    **zone_update,
                    "risk_score": risk,
                    "priority_tier": tier,
                    "updated_at": datetime.now(
                        timezone.utc
                    ).isoformat(),
                }
            }
        )

        updated_zones.append({
            "zone_id": zone["id"],
            "zone_name": zone.get("name"),
            "risk_score": risk,
            "priority_tier": tier,
            "breakdown": breakdown,
        })

    return updated_zones
async def reallocate_incident_shelters(db, district):
    """
    Reallocate shelters for all zones in a district after
    incident-driven risk changes.
    """

    zones = await db.zones.find(
        {"district": district},
        {"_id": 0}
    ).to_list(100)

    shelters = await db.shelters.find(
        {"district": district},
        {"_id": 0}
    ).to_list(100)

    if not zones or not shelters:
        return {
            "allocations": {},
            "updated_zones": [],
            "reallocation_logs": [],
        }

    result = allocate_shelters_for_zones(
        zones,
        shelters
    )

    updated_zones = []

    for zid, alloc in result["allocations"].items():

        shelter_id = alloc.get("shelter_id")

        await db.zones.update_one(
            {"id": zid},
            {
                "$set": {
                    "assigned_shelter_id": shelter_id,
                    "shelter_allocation_updated_at":
                        now_iso(),
                }
            }
        )

        updated_zones.append({
            "zone_id": zid,
            "shelter_id": shelter_id,
            "shelter_name": alloc.get("shelter_name"),
            "allocated_population":
                alloc.get("allocated_population", 0),
            "reason": alloc.get("reason"),
        })
        updated_zones = []

        roads = await db.roads.find(
            {"district": district},
            {"_id": 0}
        ).to_list(100)
        
        for zid, alloc in result["allocations"].items():
        
            shelter_id = alloc.get("shelter_id")
        
            await db.zones.update_one(
                {"id": zid},
                {
                    "$set": {
                        "assigned_shelter_id": shelter_id,
                        "shelter_allocation_updated_at":
                            now_iso(),
                    }
                }
            )
        
            route_result = None
        
            if shelter_id:
                zone = next(
                    (z for z in zones if z.get("id") == zid),
                    None
                )
        
                shelter = next(
                    (s for s in shelters if s.get("id") == shelter_id),
                    None
                )
        
                if zone and shelter:
                    route_result = evaluate_and_select_safe_route(
                        zone["center_coord"],
                        shelter["coordinates"],
                        zone["name"],
                        shelter["name"],
                        roads
                    )
        
            updated_zones.append({
                "zone_id": zid,
                "shelter_id": shelter_id,
                "shelter_name": alloc.get("shelter_name"),
                "allocated_population":
                    alloc.get("allocated_population", 0),
                "reason": alloc.get("reason"),
                "route": route_result,
            })

    return {
        "allocations": result["allocations"],
        "updated_zones": updated_zones,
        "reallocation_logs": result["reallocation_logs"],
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

 
            affected_zones = await update_incident_zone_risk(
                db,
                updated
            )
            shelter_result = await reallocate_incident_shelters(
                db,
                event["district"]
            )
            
            updated["affected_zone_ids"] = [
                zone["zone_id"]
                for zone in affected_zones
            ]
            
            if affected_zones:
                await db.incidents.update_one(
                    {"id": updated["id"]},
                    {
                        "$set": {
                            "affected_zone_ids": updated["affected_zone_ids"],
                            "last_updated": datetime.now(
                                timezone.utc
                            ).isoformat(),
                        }
                    }
                )
            
            
            return {
                "action": "updated",
                "incident": updated,
                "affected_zones": affected_zones,
                "shelter_reallocation": shelter_result,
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


        affected_zones = await update_incident_zone_risk(
            db,
            updated
        )
        shelter_result = await reallocate_incident_shelters(
            db,
            event["district"]
        )
        
        updated["affected_zone_ids"] = [
            zone["zone_id"]
            for zone in affected_zones
        ]
        
        if affected_zones:
            await db.incidents.update_one(
                {"id": updated["id"]},
                {
                    "$set": {
                        "affected_zone_ids": updated["affected_zone_ids"],
                        "last_updated": datetime.now(
                            timezone.utc
                        ).isoformat(),
                    }
                }
            )
        
        
        return {
            "action": "updated",
            "incident": updated,
            "affected_zones": affected_zones,
            "shelter_reallocation": shelter_result,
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
    
    affected_zones = await update_incident_zone_risk(
        db,
        incident
    )
    shelter_result = await reallocate_incident_shelters(
        db,
        event["district"]
    )
    
    incident["affected_zone_ids"] = [
        zone["zone_id"]
        for zone in affected_zones
    ]
    
    if affected_zones:
        await db.incidents.update_one(
            {"id": incident["id"]},
            {
                "$set": {
                    "affected_zone_ids": incident["affected_zone_ids"],
                    "last_updated": datetime.now(timezone.utc).isoformat(),
                }
            }
        )
    

    return {
        "action": "created",
        "incident": incident,
        "affected_zones": affected_zones,
        "shelter_reallocation": shelter_result,
    }
