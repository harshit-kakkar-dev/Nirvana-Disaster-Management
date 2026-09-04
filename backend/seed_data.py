from datetime import datetime, timezone
from auth import hash_password

def get_initial_seed_data():
    now_iso = datetime.now(timezone.utc).isoformat()

    # ======================================================================
    # 1. USERS (Judge Demo Accounts)
    # ======================================================================
    users = [
        {
            "id": "usr-admin-01",
            "email": "admin@nirvana.gov.in",
            "password_hash": hash_password("AdminPassword@123"),
            "name": "Director R. Nair (Control Room)",
            "role": "admin",
            "district": "Ernakulam",
            "unit_code": "CR-HQ",
            "created_at": now_iso,
        },
        {
            "id": "usr-resp-05",
            "email": "responder@nirvana.gov.in",
            "password_hash": hash_password("ResponderPass@123"),
            "name": "Commander A. Sharma (Unit R-05)",
            "role": "responder",
            "district": "Ernakulam",
            "unit_code": "R-05",
            "created_at": now_iso,
        },
        {
            "id": "usr-citz-01",
            "email": "citizen@nirvana.gov.in",
            "password_hash": hash_password("CitizenPass@123"),
            "name": "Priya V. (Aluva Zone Resident)",
            "role": "citizen",
            "district": "Ernakulam",
            "unit_code": None,
            "created_at": now_iso,
        },
    ]

    # ======================================================================
    # 2. ERNAKULAM ZONES — Periyar River Basin
    # ======================================================================
    zones_ernakulam = [
        {
            "id": "zone-ekm-01", "district": "Ernakulam",
            "name": "Aluva Riverfront & Manappuram", "code": "EKM-ALV-01",
            "population": 28500, "vulnerable_pop": 6400,
            "elevation_m": 6.2, "flood_depth_m": 1.45, "rainfall_mm": 138.0,
            "time_to_impact_hrs": 2.5, "road_density": 3.2, "hazard_severity": 82.0,
            "risk_score": 79.5, "priority_tier": "CRITICAL — EVACUATE IMMEDIATELY",
            "boundary_geojson": {"type": "Polygon", "coordinates": [[
                [76.335, 10.102], [76.360, 10.118], [76.372, 10.105],
                [76.355, 10.090], [76.335, 10.102]]]},
            "center_coord": [10.107, 76.354],
            "assigned_shelter_id": "sh-ekm-01",
            "evacuation_progress_pct": 34, "updated_at": now_iso,
        },
        {
            "id": "zone-ekm-02", "district": "Ernakulam",
            "name": "North Paravur Estuarine Basin", "code": "EKM-NPR-02",
            "population": 34200, "vulnerable_pop": 7800,
            "elevation_m": 4.5, "flood_depth_m": 0.95, "rainfall_mm": 115.0,
            "time_to_impact_hrs": 4.0, "road_density": 4.1, "hazard_severity": 68.0,
            "risk_score": 64.2, "priority_tier": "HIGH — EVACUATE SOON",
            "boundary_geojson": {"type": "Polygon", "coordinates": [[
                [76.220, 10.130], [76.250, 10.150], [76.265, 10.135],
                [76.235, 10.115], [76.220, 10.130]]]},
            "center_coord": [10.141, 76.242],
            "assigned_shelter_id": "sh-ekm-02",
            "evacuation_progress_pct": 20, "updated_at": now_iso,
        },
        {
            "id": "zone-ekm-03", "district": "Ernakulam",
            "name": "Eloor Industrial River Island", "code": "EKM-ELR-03",
            "population": 19400, "vulnerable_pop": 3200,
            "elevation_m": 8.0, "flood_depth_m": 0.60, "rainfall_mm": 92.0,
            "time_to_impact_hrs": 6.0, "road_density": 4.8, "hazard_severity": 54.0,
            "risk_score": 48.0, "priority_tier": "MEDIUM — PREPARE / MONITOR",
            "boundary_geojson": {"type": "Polygon", "coordinates": [[
                [76.285, 10.075], [76.315, 10.088], [76.325, 10.070],
                [76.295, 10.060], [76.285, 10.075]]]},
            "center_coord": [10.078, 76.305],
            "assigned_shelter_id": "sh-ekm-02",
            "evacuation_progress_pct": 12, "updated_at": now_iso,
        },
        {
            "id": "zone-ekm-04", "district": "Ernakulam",
            "name": "Kalamassery Urban Drainage Belt", "code": "EKM-KLM-04",
            "population": 41000, "vulnerable_pop": 6100,
            "elevation_m": 18.0, "flood_depth_m": 0.25, "rainfall_mm": 65.0,
            "time_to_impact_hrs": 10.0, "road_density": 7.5, "hazard_severity": 30.0,
            "risk_score": 28.5, "priority_tier": "MEDIUM — PREPARE / MONITOR",
            "boundary_geojson": {"type": "Polygon", "coordinates": [[
                [76.310, 10.040], [76.345, 10.055], [76.355, 10.035],
                [76.320, 10.025], [76.310, 10.040]]]},
            "center_coord": [10.043, 76.332],
            "assigned_shelter_id": "sh-ekm-03",
            "evacuation_progress_pct": 5, "updated_at": now_iso,
        },
        {
            "id": "zone-ekm-05", "district": "Ernakulam",
            "name": "Kakkanad Highland Safe Corridor", "code": "EKM-KKN-05",
            "population": 48000, "vulnerable_pop": 5200,
            "elevation_m": 36.0, "flood_depth_m": 0.0, "rainfall_mm": 45.0,
            "time_to_impact_hrs": 24.0, "road_density": 8.8, "hazard_severity": 15.0,
            "risk_score": 14.0, "priority_tier": "LOW — MONITOR",
            "boundary_geojson": {"type": "Polygon", "coordinates": [[
                [76.335, 9.995], [76.375, 10.015], [76.385, 9.990],
                [76.345, 9.975], [76.335, 9.995]]]},
            "center_coord": [9.998, 76.358],
            "assigned_shelter_id": "sh-ekm-04",
            "evacuation_progress_pct": 0, "updated_at": now_iso,
        },
    ]

    # ======================================================================
    # 3. CUTTACK ZONES — Mahanadi Delta & Coastal Cyclone Convergence
    # ======================================================================
    zones_cuttack = [
        {
            "id": "zone-ctc-01", "district": "Cuttack",
            "name": "Jagatpur & Mahanadi Riverbank", "code": "CTC-JGP-01",
            "population": 32000, "vulnerable_pop": 7200,
            "elevation_m": 5.5, "flood_depth_m": 1.20, "rainfall_mm": 128.0,
            "time_to_impact_hrs": 3.0, "road_density": 3.6, "hazard_severity": 78.0,
            "risk_score": 74.8, "priority_tier": "CRITICAL — EVACUATE IMMEDIATELY",
            "boundary_geojson": {"type": "Polygon", "coordinates": [[
                [85.848, 20.510], [85.880, 20.525], [85.895, 20.510],
                [85.870, 20.495], [85.848, 20.510]]]},
            "center_coord": [20.512, 85.872],
            "assigned_shelter_id": "sh-ctc-01",
            "evacuation_progress_pct": 28, "updated_at": now_iso,
        },
        {
            "id": "zone-ctc-02", "district": "Cuttack",
            "name": "Kathajodi Delta Estuary Belt", "code": "CTC-KTJ-02",
            "population": 41500, "vulnerable_pop": 9000,
            "elevation_m": 4.0, "flood_depth_m": 0.85, "rainfall_mm": 108.0,
            "time_to_impact_hrs": 5.0, "road_density": 4.2, "hazard_severity": 66.0,
            "risk_score": 62.5, "priority_tier": "HIGH — EVACUATE SOON",
            "boundary_geojson": {"type": "Polygon", "coordinates": [[
                [85.860, 20.445], [85.895, 20.455], [85.905, 20.435],
                [85.875, 20.425], [85.860, 20.445]]]},
            "center_coord": [20.440, 85.882],
            "assigned_shelter_id": "sh-ctc-02",
            "evacuation_progress_pct": 18, "updated_at": now_iso,
        },
        {
            "id": "zone-ctc-03", "district": "Cuttack",
            "name": "Chauliaganj Old City Depression", "code": "CTC-CHL-03",
            "population": 27800, "vulnerable_pop": 4500,
            "elevation_m": 9.0, "flood_depth_m": 0.35, "rainfall_mm": 82.0,
            "time_to_impact_hrs": 7.5, "road_density": 6.1, "hazard_severity": 42.0,
            "risk_score": 41.5, "priority_tier": "MEDIUM — PREPARE / MONITOR",
            "boundary_geojson": {"type": "Polygon", "coordinates": [[
                [85.870, 20.475], [85.895, 20.485], [85.900, 20.470],
                [85.878, 20.462], [85.870, 20.475]]]},
            "center_coord": [20.473, 85.885],
            "assigned_shelter_id": "sh-ctc-03",
            "evacuation_progress_pct": 8, "updated_at": now_iso,
        },
        {
            "id": "zone-ctc-04", "district": "Cuttack",
            "name": "CDA Sector Upland Zone", "code": "CTC-CDA-04",
            "population": 52000, "vulnerable_pop": 5800,
            "elevation_m": 28.0, "flood_depth_m": 0.05, "rainfall_mm": 55.0,
            "time_to_impact_hrs": 18.0, "road_density": 8.5, "hazard_severity": 18.0,
            "risk_score": 17.5, "priority_tier": "LOW — MONITOR",
            "boundary_geojson": {"type": "Polygon", "coordinates": [[
                [85.918, 20.462], [85.948, 20.475], [85.955, 20.458],
                [85.925, 20.445], [85.918, 20.462]]]},
            "center_coord": [20.462, 85.938],
            "assigned_shelter_id": "sh-ctc-04",
            "evacuation_progress_pct": 0, "updated_at": now_iso,
        },
    ]

    # ======================================================================
    # 4. SHELTERS — Ernakulam
    # ======================================================================
    shelters_ernakulam = [
        {"id": "sh-ekm-01", "district": "Ernakulam",
         "name": "UC College Aluva Indoor Campus Relief Center", "code": "SH-ALV-01",
         "coordinates": [10.122, 76.348], "max_capacity": 2500,
         "current_occupancy": 1650, "available_capacity": 850,
         "medical_support": True, "accessibility_rating": 4.8, "food_water_days": 6,
         "power_backup": True, "hazard_exposure_score": 18.0, "status": "OPEN",
         "updated_at": now_iso},
        {"id": "sh-ekm-02", "district": "Ernakulam",
         "name": "CUSAT Indoor Stadium & High Ground Complex", "code": "SH-CUSAT-02",
         "coordinates": [10.043, 76.326], "max_capacity": 3500,
         "current_occupancy": 1100, "available_capacity": 2400,
         "medical_support": True, "accessibility_rating": 4.9, "food_water_days": 8,
         "power_backup": True, "hazard_exposure_score": 6.0, "status": "OPEN",
         "updated_at": now_iso},
        {"id": "sh-ekm-03", "district": "Ernakulam",
         "name": "Rajagiri Hilltop Multipurpose Shelter", "code": "SH-RJG-03",
         "coordinates": [10.012, 76.362], "max_capacity": 2000,
         "current_occupancy": 400, "available_capacity": 1600,
         "medical_support": True, "accessibility_rating": 4.7, "food_water_days": 7,
         "power_backup": True, "hazard_exposure_score": 4.0, "status": "OPEN",
         "updated_at": now_iso},
        {"id": "sh-ekm-04", "district": "Ernakulam",
         "name": "District Collectorate Kakkanad Emergency Camp", "code": "SH-KKN-04",
         "coordinates": [9.995, 76.353], "max_capacity": 4500,
         "current_occupancy": 650, "available_capacity": 3850,
         "medical_support": True, "accessibility_rating": 5.0, "food_water_days": 10,
         "power_backup": True, "hazard_exposure_score": 2.0, "status": "OPEN",
         "updated_at": now_iso},
    ]

    # ======================================================================
    # 5. SHELTERS — Cuttack
    # ======================================================================
    shelters_cuttack = [
        {"id": "sh-ctc-01", "district": "Cuttack",
         "name": "Ravenshaw University Auditorium Relief Camp", "code": "SH-RVN-01",
         "coordinates": [20.490, 85.878], "max_capacity": 2800,
         "current_occupancy": 1400, "available_capacity": 1400,
         "medical_support": True, "accessibility_rating": 4.7, "food_water_days": 7,
         "power_backup": True, "hazard_exposure_score": 12.0, "status": "OPEN",
         "updated_at": now_iso},
        {"id": "sh-ctc-02", "district": "Cuttack",
         "name": "SCB Medical College Trauma Wing", "code": "SH-SCB-02",
         "coordinates": [20.462, 85.878], "max_capacity": 3200,
         "current_occupancy": 950, "available_capacity": 2250,
         "medical_support": True, "accessibility_rating": 5.0, "food_water_days": 9,
         "power_backup": True, "hazard_exposure_score": 5.0, "status": "OPEN",
         "updated_at": now_iso},
        {"id": "sh-ctc-03", "district": "Cuttack",
         "name": "Barabati Stadium Multipurpose Camp", "code": "SH-BRB-03",
         "coordinates": [20.482, 85.877], "max_capacity": 5000,
         "current_occupancy": 600, "available_capacity": 4400,
         "medical_support": True, "accessibility_rating": 4.8, "food_water_days": 10,
         "power_backup": True, "hazard_exposure_score": 4.0, "status": "OPEN",
         "updated_at": now_iso},
        {"id": "sh-ctc-04", "district": "Cuttack",
         "name": "CDA Sector-9 High Ground Community Hall", "code": "SH-CDA-04",
         "coordinates": [20.468, 85.945], "max_capacity": 2200,
         "current_occupancy": 200, "available_capacity": 2000,
         "medical_support": False, "accessibility_rating": 4.5, "food_water_days": 6,
         "power_backup": True, "hazard_exposure_score": 2.0, "status": "OPEN",
         "updated_at": now_iso},
    ]

    # ======================================================================
    # 6. ROADS — Ernakulam
    # ======================================================================
    roads_ernakulam = [
        {"id": "rd-ekm-01", "district": "Ernakulam",
         "name": "Aluva Riverbank Road (Marthanda Varma Bridge Link)", "code": "RD-ALV-LNK",
         "coordinates_polyline": [[10.107, 76.354], [10.112, 76.351], [10.118, 76.349], [10.122, 76.348]],
         "road_type": "Primary River Corridor",
         "is_blocked": False, "blockage_reason": None, "water_depth_cm": 18.0,
         "passability_rating": 3.8},
        {"id": "rd-ekm-02", "district": "Ernakulam",
         "name": "NH-544 Elevated Expressway (Aluva - Kalamassery)", "code": "RD-NH-544",
         "coordinates_polyline": [[10.107, 76.354], [10.082, 76.345], [10.060, 76.335], [10.043, 76.326]],
         "road_type": "National Elevated Highway",
         "is_blocked": False, "blockage_reason": None, "water_depth_cm": 0.0,
         "passability_rating": 5.0},
        {"id": "rd-ekm-03", "district": "Ernakulam",
         "name": "Eloor Ferry Link Road (River Submergence Zone)", "code": "RD-ELR-FRY",
         "coordinates_polyline": [[10.078, 76.305], [10.068, 76.312], [10.055, 76.320], [10.043, 76.326]],
         "road_type": "Lowland Secondary Road",
         "is_blocked": False, "blockage_reason": None, "water_depth_cm": 22.0,
         "passability_rating": 3.2},
        {"id": "rd-ekm-04", "district": "Ernakulam",
         "name": "Seaport-Airport Elevated Corridor (Kalamassery - Kakkanad)", "code": "RD-SP-AP",
         "coordinates_polyline": [[10.043, 76.326], [10.025, 76.342], [10.010, 76.355], [9.995, 76.353]],
         "road_type": "Highland Arterial Expressway",
         "is_blocked": False, "blockage_reason": None, "water_depth_cm": 0.0,
         "passability_rating": 5.0},
    ]

    # ======================================================================
    # 7. ROADS — Cuttack
    # ======================================================================
    roads_cuttack = [
        {"id": "rd-ctc-01", "district": "Cuttack",
         "name": "Jobra Anicut River Road (Mahanadi Left Bank)", "code": "RD-JBR-LB",
         "coordinates_polyline": [[20.512, 85.872], [20.505, 85.878], [20.498, 85.878], [20.490, 85.878]],
         "road_type": "Riverbank Primary Corridor",
         "is_blocked": False, "blockage_reason": None, "water_depth_cm": 25.0,
         "passability_rating": 3.5},
        {"id": "rd-ctc-02", "district": "Cuttack",
         "name": "NH-16 Cuttack Bypass Elevated Expressway", "code": "RD-NH-16",
         "coordinates_polyline": [[20.512, 85.872], [20.495, 85.885], [20.478, 85.900], [20.468, 85.945]],
         "road_type": "National Elevated Highway",
         "is_blocked": False, "blockage_reason": None, "water_depth_cm": 0.0,
         "passability_rating": 5.0},
        {"id": "rd-ctc-03", "district": "Cuttack",
         "name": "Kathajodi Delta Village Link", "code": "RD-KTJ-DL",
         "coordinates_polyline": [[20.440, 85.882], [20.450, 85.880], [20.458, 85.878], [20.462, 85.878]],
         "road_type": "Lowland Delta Road",
         "is_blocked": False, "blockage_reason": None, "water_depth_cm": 30.0,
         "passability_rating": 3.0},
        {"id": "rd-ctc-04", "district": "Cuttack",
         "name": "Ring Road CDA Sector Highland Loop", "code": "RD-CDA-LOOP",
         "coordinates_polyline": [[20.482, 85.877], [20.475, 85.900], [20.470, 85.925], [20.468, 85.945]],
         "road_type": "Highland Ring Road",
         "is_blocked": False, "blockage_reason": None, "water_depth_cm": 0.0,
         "passability_rating": 5.0},
    ]

    # ======================================================================
    # 8. RESPONDER UNITS — Ernakulam
    # ======================================================================
    responder_units_ernakulam = [
        {"id": "resp-u-01", "district": "Ernakulam", "unit_code": "R-05",
         "team_lead": "Commander A. Sharma", "contact": "+91-9447012345",
         "current_location": [10.109, 76.352],
         "assigned_zone_id": "zone-ekm-01", "assigned_shelter_id": "sh-ekm-01",
         "assigned_route_id": "rt-ekm-01", "status": "ON_SCENE",
         "vehicle_type": "Amphibious Rescue Craft + Heavy NDRF Carrier",
         "personnel_count": 10, "last_updated": now_iso},
        {"id": "resp-u-02", "district": "Ernakulam", "unit_code": "R-12",
         "team_lead": "Capt. K. Varma", "contact": "+91-9447088990",
         "current_location": [10.138, 76.245],
         "assigned_zone_id": "zone-ekm-02", "assigned_shelter_id": "sh-ekm-02",
         "assigned_route_id": "rt-ekm-02", "status": "EN_ROUTE",
         "vehicle_type": "Kerala Fire & Rescue Swift Inflatable Craft",
         "personnel_count": 8, "last_updated": now_iso},
        {"id": "resp-u-03", "district": "Ernakulam", "unit_code": "R-08",
         "team_lead": "Officer M. Thomas", "contact": "+91-9447033445",
         "current_location": [10.045, 76.328],
         "assigned_zone_id": "zone-ekm-04", "assigned_shelter_id": "sh-ekm-02",
         "assigned_route_id": "rt-ekm-03", "status": "AVAILABLE",
         "vehicle_type": "District Civil Defence Evacuation Bus",
         "personnel_count": 6, "last_updated": now_iso},
    ]

    # ======================================================================
    # 9. RESPONDER UNITS — Cuttack
    # ======================================================================
    responder_units_cuttack = [
        {"id": "resp-u-c-01", "district": "Cuttack", "unit_code": "C-04",
         "team_lead": "Inspector B. Mohanty", "contact": "+91-9437011122",
         "current_location": [20.510, 85.874],
         "assigned_zone_id": "zone-ctc-01", "assigned_shelter_id": "sh-ctc-01",
         "assigned_route_id": None, "status": "ON_SCENE",
         "vehicle_type": "ODRAF Cyclone Rescue Truck & Boat",
         "personnel_count": 12, "last_updated": now_iso},
        {"id": "resp-u-c-02", "district": "Cuttack", "unit_code": "C-07",
         "team_lead": "Sr. Officer S. Behera", "contact": "+91-9437055667",
         "current_location": [20.442, 85.880],
         "assigned_zone_id": "zone-ctc-02", "assigned_shelter_id": "sh-ctc-02",
         "assigned_route_id": None, "status": "EN_ROUTE",
         "vehicle_type": "NDRF Delta Zone Amphibious Vehicle",
         "personnel_count": 9, "last_updated": now_iso},
    ]

    # ======================================================================
    # 10. GOVERNMENT ALERTS
    # ======================================================================
    government_alerts = [
        {"id": "alt-imd-001", "source": "IMD",
         "external_id": "IMD-NOWCAST-KER-2026-0891",
         "disaster_type": "Flash Flood & Severe Cloudburst", "severity": "Severe",
         "headline": "RED ALERT: Extremely Heavy Rainfall across Periyar Catchment Basin",
         "description": "Periyar river gauge at Neeleswaram crossing High Danger Mark (7.2m). Intense convective cells active over Idukki & Ernakulam foothills. Sudden surge expected in lower reaches of Aluva within 3 hours.",
         "affected_area": "Ernakulam District (Aluva, Paravur, Eloor, Kalamassery taluks)",
         "district": "Ernakulam",
         "issued_time": "14:25 IST", "expiry_time": "22:00 IST", "is_live": False},
        {"id": "alt-sachet-002", "source": "NDMA_SACHET",
         "external_id": "SACHET-CAP-KL-2026-0442",
         "disaster_type": "Riverine Dam Discharge Advisory", "severity": "Extreme",
         "headline": "NDMA SACHET: Bhoothathankettu & Idamalayar Shutter Discharge Escalated to 850 cumecs",
         "description": "Emergency evacuation protocol activated for low-lying riverine settlements within 500m of Periyar riverbanks. Move to designated high-elevation relief shelters immediately.",
         "affected_area": "Periyar Riverbank Zone A & B", "district": "Ernakulam",
         "issued_time": "14:30 IST", "expiry_time": "20:00 IST", "is_live": False},
        {"id": "alt-imd-003", "source": "IMD",
         "external_id": "IMD-CYCLONE-OD-2026-0117",
         "disaster_type": "Coastal Cyclone Landfall Advisory", "severity": "Extreme",
         "headline": "IMD: Deep Depression intensifying into Cyclone approaching Odisha coast",
         "description": "Landfall expected between Puri and Paradip within 24-30 hours. Wind speeds gusting 110-120 kmph. Storm surge of 1.5m over Mahanadi delta villages.",
         "affected_area": "Cuttack, Kendrapara, Jagatsinghpur delta districts",
         "district": "Cuttack",
         "issued_time": "13:45 IST", "expiry_time": "48h forecast", "is_live": False},
        {"id": "alt-sachet-004", "source": "NDMA_SACHET",
         "external_id": "SACHET-CAP-OD-2026-0083",
         "disaster_type": "Mahanadi Barrage Discharge Alert", "severity": "Severe",
         "headline": "NDMA SACHET: Hirakud Barrage releasing 6.5 Lakh cusecs — Delta villages on high alert",
         "description": "Downstream flood surge expected across Mahanadi & Kathajodi delta. Immediate pre-emptive evacuation of Jagatpur, Chauliaganj, and Delta villages.",
         "affected_area": "Cuttack Delta Villages (Jagatpur, Kathajodi, Chauliaganj)",
         "district": "Cuttack",
         "issued_time": "14:10 IST", "expiry_time": "24h forecast", "is_live": False},
    ]

    # ======================================================================
    # 11. INITIAL INCIDENT TIMELINE
    # ======================================================================
    incident_timeline = [
        {"id": "tl-01", "timestamp": "14:15 IST",
         "event_type": "MET_UPDATE",
         "description": "IMD Doppler Weather Radar Kochi recorded 138mm/hr precipitation over Periyar catchment.",
         "severity": "WARNING", "source": "IMD Doppler Radar", "district": "Ernakulam"},
        {"id": "tl-02", "timestamp": "14:20 IST",
         "event_type": "RISK_RECALCULATION",
         "description": "Dynamic Risk Engine recalculated Aluva Riverfront score to 79.5 (CRITICAL).",
         "severity": "CRITICAL", "source": "NIRVANA Risk Engine", "district": "Ernakulam"},
        {"id": "tl-03", "timestamp": "14:22 IST",
         "event_type": "SHELTER_ALLOCATED",
         "description": "Allocated 850 evacuees from Aluva Zone to UC College Shelter SH-ALV-01.",
         "severity": "INFO", "source": "NIRVANA Allocation Engine", "district": "Ernakulam"},
        {"id": "tl-04", "timestamp": "14:25 IST",
         "event_type": "DISPATCH",
         "description": "Unit R-05 (Amphibious NDRF Craft) arrived ON SCENE at Aluva Manappuram.",
         "severity": "SUCCESS", "source": "Control Room Command", "district": "Ernakulam"},
        {"id": "tl-c-01", "timestamp": "13:50 IST",
         "event_type": "MET_UPDATE",
         "description": "IMD Cyclone Warning Division tracked Deep Depression intensifying towards Odisha coast.",
         "severity": "WARNING", "source": "IMD Cyclone Division", "district": "Cuttack"},
        {"id": "tl-c-02", "timestamp": "14:05 IST",
         "event_type": "RISK_RECALCULATION",
         "description": "Dynamic Risk Engine recalculated Jagatpur riverbank risk to 74.8 (CRITICAL).",
         "severity": "CRITICAL", "source": "NIRVANA Risk Engine", "district": "Cuttack"},
        {"id": "tl-c-03", "timestamp": "14:15 IST",
         "event_type": "DISPATCH",
         "description": "ODRAF Unit C-04 arrived ON SCENE at Jagatpur riverbank evacuation staging.",
         "severity": "SUCCESS", "source": "Control Room Command", "district": "Cuttack"},
    ]

    return {
        "users": users,
        "zones": zones_ernakulam + zones_cuttack,
        "shelters": shelters_ernakulam + shelters_cuttack,
        "roads": roads_ernakulam + roads_cuttack,
        "responder_units": responder_units_ernakulam + responder_units_cuttack,
        "government_alerts": government_alerts,
        "incident_timeline": incident_timeline,
    }
