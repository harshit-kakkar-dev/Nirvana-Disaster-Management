from datetime import datetime, timezone
from typing import Dict, Any, List
from risk_engine import calculate_zone_risk
from shelter_engine import allocate_shelters_for_zones
from routing_engine import evaluate_and_select_safe_route

# District-aware escalation parameters — real world scenarios vary.
SCENARIOS = {
    "Ernakulam": {
        "headline": "Periyar River Basin rainfall +65mm/hr — river gauge breached MFL 8.4m.",
        "rainfall_delta": 65.0,
        "water_delta": 0.85,
        "riverbank_zone_keywords": ["Aluva", "Paravur"],
        "midlow_zone_keywords": ["Eloor"],
        "blocked_road_keywords": ["Riverbank", "Eloor"],
        "primary_shelter_code": "SH-ALV-01",
        "responder_unit_code": "R-05",
    },
    "Cuttack": {
        "headline": "Mahanadi delta cyclone convergence — Hirakud releasing 6.5L cusecs, storm surge 1.5m.",
        "rainfall_delta": 55.0,
        "water_delta": 0.75,
        "riverbank_zone_keywords": ["Jagatpur", "Mahanadi"],
        "midlow_zone_keywords": ["Kathajodi"],
        "blocked_road_keywords": ["Jobra", "Kathajodi"],
        "primary_shelter_code": "SH-RVN-01",
        "responder_unit_code": "C-04",
    },
    "Koshi_Basin": {
        "headline": "DHM Nepal: 322.8mm/24h at Kathmandu Airport — Bagmati at 6.0m, Koshi Barrage releasing 5.6L cusecs, Roshi Khola cloudburst devastating Kavre.",
        "rainfall_delta": 120.0,  # extreme cloudburst — 24h rainfall was itself already 322.8mm
        "water_delta": 1.10,
        "riverbank_zone_keywords": ["Bagmati", "Roshi Khola", "Koshi Barrage"],
        "midlow_zone_keywords": ["Sunkoshi"],
        "blocked_road_keywords": ["Araniko", "BP Koirala"],
        "primary_shelter_code": "SH-KTM-TDK-01",
        "responder_unit_code": "N-01",
    },
}


async def execute_disaster_escalation(db, district: str = "Ernakulam") -> Dict[str, Any]:
    scenario = SCENARIOS.get(district, SCENARIOS["Ernakulam"])
    now_time = datetime.now(timezone.utc).strftime("%H:%M:%S UTC")
    now_iso = datetime.now(timezone.utc).isoformat()
    logs = []

    zones = await db.zones.find({"district": district}, {"_id": 0}).to_list(100)
    shelters = await db.shelters.find({"district": district}, {"_id": 0}).to_list(100)
    roads = await db.roads.find({"district": district}, {"_id": 0}).to_list(100)

    logs.append({
        "step": 1,
        "action": "METEOROLOGICAL_ESCALATION",
        "description": scenario["headline"],
    })

    # 2. Escalate zone hazard by proximity to riverbank
    riverbank_kw = scenario["riverbank_zone_keywords"]
    midlow_kw = scenario["midlow_zone_keywords"]

    for z in zones:
        name = z["name"]
        if any(kw in name for kw in riverbank_kw):
            z["rainfall_mm"] += scenario["rainfall_delta"]
            z["flood_depth_m"] += scenario["water_delta"]
            z["time_to_impact_hrs"] = max(0.5, z["time_to_impact_hrs"] - 1.5)
            z["hazard_severity"] = min(100.0, z["hazard_severity"] + 15.0)
        elif any(kw in name for kw in midlow_kw):
            z["rainfall_mm"] += scenario["rainfall_delta"] * 0.7
            z["flood_depth_m"] += scenario["water_delta"] * 0.6
            z["time_to_impact_hrs"] = max(1.0, z["time_to_impact_hrs"] - 2.0)
            z["hazard_severity"] = min(100.0, z["hazard_severity"] + 20.0)
        else:
            z["rainfall_mm"] += scenario["rainfall_delta"] * 0.3

        new_risk, new_tier, _ = calculate_zone_risk(z)
        z["risk_score"] = new_risk
        z["priority_tier"] = new_tier
        z["updated_at"] = now_iso
        await db.zones.update_one({"id": z["id"]}, {"$set": z})

    # Sort by risk to report the top zone
    zones.sort(key=lambda z: z.get("risk_score", 0), reverse=True)
    top_zone = zones[0] if zones else None
    logs.append({
        "step": 2,
        "action": "RISK_RECALCULATION",
        "description": (
            f"Zone priorities updated: '{top_zone['name']}' surged to Risk {top_zone['risk_score']} ({top_zone['priority_tier']})."
            if top_zone else "Zone recalculation completed."
        ),
    })

    # 3. Block low-lying roads
    blocked_kw = scenario["blocked_road_keywords"]
    for r in roads:
        if any(kw in r["name"] for kw in blocked_kw):
            r["is_blocked"] = True
            r["water_depth_cm"] = 85.0
            r["passability_rating"] = 0.0
            r["blockage_reason"] = f"Submerged under 85cm rapid flood water. {r['name']} closed by authority."
            await db.roads.update_one({"id": r["id"]}, {"$set": r})

    logs.append({
        "step": 3,
        "action": "ROAD_NETWORK_BLOCKAGE",
        "description": f"Road blockage: riverbank & delta corridors submerged with 85cm floodwater in {district}.",
    })

    # 4. Fill primary shelter to trigger reallocation
    primary_code = scenario["primary_shelter_code"]
    for s in shelters:
        if s.get("code") == primary_code:
            s["current_occupancy"] = s["max_capacity"] - 30
            s["available_capacity"] = 30
            s["status"] = "NEAR_CAPACITY"
            s["hazard_exposure_score"] = 45.0
            await db.shelters.update_one({"id": s["id"]}, {"$set": s})

    logs.append({
        "step": 4,
        "action": "SHELTER_CAPACITY_LIMIT",
        "description": f"Primary shelter {primary_code} reached 98.8% capacity — reallocation engine triggered.",
    })

    # 5. Dynamic reallocation
    fresh_shelters = await db.shelters.find({"district": district}, {"_id": 0}).to_list(100)
    realloc_result = allocate_shelters_for_zones(zones, fresh_shelters)
    allocations = realloc_result["allocations"]

    for zone_id, alloc in allocations.items():
        if alloc.get("shelter_id"):
            await db.zones.update_one({"id": zone_id}, {"$set": {"assigned_shelter_id": alloc["shelter_id"]}})

    logs.append({
        "step": 5,
        "action": "DYNAMIC_SHELTER_REALLOCATION",
        "description": "Zone → shelter allocations recomputed on live capacity and hazard exposure.",
    })

    # 6. Re-evaluate routes for the top zone
    updated_roads = await db.roads.find({"district": district}, {"_id": 0}).to_list(100)
    route_calc = None
    assigned_shelter = None
    if top_zone and allocations.get(top_zone["id"], {}).get("shelter_id"):
        assigned_shelter = next(
            (s for s in fresh_shelters if s["id"] == allocations[top_zone["id"]]["shelter_id"]),
            fresh_shelters[0] if fresh_shelters else None,
        )
        if assigned_shelter:
            route_calc = evaluate_and_select_safe_route(
                top_zone["center_coord"],
                assigned_shelter["coordinates"],
                top_zone["name"],
                assigned_shelter["name"],
                updated_roads,
            )
            logs.append({
                "step": 6,
                "action": "HAZARD_AWARE_ROUTING",
                "description": f"Safe route switch: {route_calc['recommended']['why_selected']}",
            })

    # 7. Reassign the primary responder unit
    unit_code = scenario["responder_unit_code"]
    if top_zone and assigned_shelter:
        await db.responder_units.update_one(
            {"unit_code": unit_code},
            {"$set": {
                "status": "EVACUATING",
                "assigned_zone_id": top_zone["id"],
                "assigned_shelter_id": assigned_shelter["id"],
                "last_updated": now_iso,
            }},
        )
        logs.append({
            "step": 7,
            "action": "RESPONDER_DISPATCH_UPDATED",
            "description": f"Unit {unit_code} reassigned: escorting priority batch to {assigned_shelter['name']}.",
        })

    # 8. Record timeline + state
    for l in logs:
        tl_item = {
            "id": f"tl-sim-{l['step']}-{int(datetime.now(timezone.utc).timestamp())}",
            "timestamp": now_time,
            "event_type": l["action"],
            "description": l["description"],
            "severity": "CRITICAL" if ("ESCALATION" in l["action"] or "BLOCKAGE" in l["action"]) else "INFO",
            "source": "NIRVANA Replanning Engine (Simulation)",
            "district": district,
        }
        await db.incident_timeline.insert_one(tl_item)

    await db.simulation_state.update_one(
        {"district": district},
        {"$set": {
            "district": district,
            "is_active": True,
            "step": "ESCALATED",
            "water_level_rise_m": scenario["water_delta"],
            "rainfall_increase_mm": scenario["rainfall_delta"],
            "simulated_blocked_roads": [r.get("code") for r in roads if any(kw in r["name"] for kw in blocked_kw)],
            "last_escalated_at": now_iso,
        }},
        upsert=True,
    )

    return {
        "status": "success",
        "simulation_mode": True,
        "message": f"DISASTER ESCALATION SIMULATION COMPLETED for {district}",
        "steps_executed": logs,
        "recommended_route": route_calc["recommended"] if route_calc else None,
        "timestamp": now_time,
    }


async def execute_simulation_reset(db, district: str = "Ernakulam") -> Dict[str, Any]:
    from seed_data import get_initial_seed_data
    seed = get_initial_seed_data()
    now_time = datetime.now(timezone.utc).strftime("%H:%M:%S UTC")

    await db.zones.delete_many({"district": district})
    docs = [z for z in seed["zones"] if z["district"] == district]
    if docs:
        await db.zones.insert_many(docs)

    await db.shelters.delete_many({"district": district})
    docs = [s for s in seed["shelters"] if s["district"] == district]
    if docs:
        await db.shelters.insert_many(docs)

    await db.roads.delete_many({"district": district})
    docs = [r for r in seed["roads"] if r["district"] == district]
    if docs:
        await db.roads.insert_many(docs)

    await db.responder_units.delete_many({"district": district})
    docs = [u for u in seed["responder_units"] if u["district"] == district]
    if docs:
        await db.responder_units.insert_many(docs)

    # Purge simulation-generated timeline rows for this district so a "reset
    # to baseline" doesn't leave contradictory history. Preserve real citizen
    # SOS entries (tl-sos-*) so genuine incident history survives a demo reset.
    await db.incident_timeline.delete_many({
        "district": district,
        "id": {"$not": {"$regex": r"^tl-sos-"}},
    })
    docs = [t for t in seed["incident_timeline"] if t["district"] == district]
    if docs:
        await db.incident_timeline.insert_many(docs)

    await db.simulation_state.update_one(
        {"district": district},
        {"$set": {
            "district": district,
            "is_active": False,
            "step": "BASELINE",
            "water_level_rise_m": 0.0,
            "rainfall_increase_mm": 0.0,
            "simulated_blocked_roads": [],
            "last_escalated_at": None,
        }},
        upsert=True,
    )

    await db.incident_timeline.insert_one({
        "id": f"tl-rst-{int(datetime.now(timezone.utc).timestamp())}",
        "timestamp": now_time,
        "event_type": "SIMULATION_RESET",
        "description": f"Simulation reset to verified baseline dataset for {district}.",
        "severity": "INFO",
        "source": "NIRVANA Command Center",
        "district": district,
    })

    return {"status": "success", "message": f"Simulation reset to baseline for {district}."}
