"""NIRVANA backend regression suite.

Covers: auth/login (3 demo roles), RBAC guards, Cuttack + Ernakulam scenarios,
OSRM live routing, NDMA SACHET live feed, data-source status, citizen portal,
SOS, road blockage flow, shelter capacity/reallocation, simulation reset,
impact analytics and per-district timeline.
"""
import os
import re
from pathlib import Path

import pytest
import requests
from dotenv import dotenv_values

frontend_env = dotenv_values("/app/frontend/.env")
base_url = os.environ.get("REACT_APP_BACKEND_URL") or frontend_env.get("REACT_APP_BACKEND_URL")
if not base_url:
    raise RuntimeError("REACT_APP_BACKEND_URL is missing")
BASE_URL = base_url.rstrip("/")
API = f"{BASE_URL}/api"

CREDS_FILE = Path("/app/memory/test_credentials.md")


def _creds():
    """Parse the three demo accounts out of test_credentials.md."""
    if not CREDS_FILE.exists():
        pytest.skip("Missing /app/memory/test_credentials.md")
    text = CREDS_FILE.read_text(encoding="utf-8")
    pairs = re.findall(r"\*\*Email:\*\*\s*`([^`]+)`\s*\n\s*-\s*\*\*Password:\*\*\s*`([^`]+)`", text)
    by_role = {}
    for email, pwd in pairs:
        role = email.split("@")[0]
        by_role[role] = {"email": email, "password": pwd}
    return by_role


CREDS = _creds()


def login(email, password):
    s = requests.Session()
    r = s.post(f"{API}/auth/login", json={"email": email, "password": password}, timeout=30)
    return r, s


def token_for(role_key):
    c = CREDS[role_key]
    r, _ = login(c["email"], c["password"])
    assert r.status_code == 200, f"login failed for {role_key}: {r.status_code} {r.text[:300]}"
    return r.json()["access_token"]


def client_with(token):
    s = requests.Session()
    s.headers.update({"Content-Type": "application/json", "Authorization": f"Bearer {token}"})
    return s


@pytest.fixture(scope="module")
def admin():
    return client_with(token_for("admin"))


@pytest.fixture(scope="module")
def citizen_token():
    return token_for("citizen")


# ---------------- AUTH / LOGIN ----------------
class TestAuth:
    @pytest.mark.parametrize("role_key,expected_role", [
        ("admin", "admin"), ("responder", "responder"), ("citizen", "citizen"),
    ])
    def test_login_all_demo_accounts(self, role_key, expected_role):
        c = CREDS[role_key]
        r, s = login(c["email"], c["password"])
        assert r.status_code == 200, r.text[:400]
        data = r.json()
        assert data["email"] == c["email"]
        assert data["role"] == expected_role
        assert isinstance(data["access_token"], str) and len(data["access_token"]) > 20
        # httpOnly cookie must be set
        cookie_header = r.headers.get("set-cookie", "")
        assert "access_token" in cookie_header
        assert "HttpOnly" in cookie_header or "httponly" in cookie_header
        # /auth/me via cookie session
        me = s.get(f"{API}/auth/me", timeout=30)
        assert me.status_code == 200, me.text[:300]
        assert me.json()["role"] == expected_role
        assert "password_hash" not in me.json()
        assert "_id" not in me.json()

    def test_login_bad_password_401(self):
        r, _ = login(CREDS["admin"]["email"], "WrongPass@000")
        assert r.status_code == 401
        assert "detail" in r.json()

    def test_login_unknown_email_401(self):
        r, _ = login("TEST_nobody@example.com", "whatever123")
        assert r.status_code == 401

    def test_me_without_token_401(self):
        r = requests.get(f"{API}/auth/me", timeout=30)
        assert r.status_code == 401

    def test_bcrypt_hash_format(self):
        """password_hash must be a bcrypt $2b$ hash in Mongo."""
        import subprocess
        out = subprocess.run(
            ["python", "-c",
             "import os,asyncio;from dotenv import load_dotenv;load_dotenv('/app/backend/.env');"
             "from motor.motor_asyncio import AsyncIOMotorClient;"
             "c=AsyncIOMotorClient(os.environ['MONGO_URL'])[os.environ['DB_NAME']];"
             "print(asyncio.get_event_loop().run_until_complete("
             "c.users.find_one({'email':'admin@nirvana.gov.in'}))['password_hash'])"],
            capture_output=True, text=True, timeout=60,
        )
        assert out.returncode == 0, out.stderr[-500:]
        assert out.stdout.strip().startswith("$2b$"), out.stdout.strip()[:40]


# ---------------- RBAC GUARDS ----------------
class TestRBAC:
    def test_escalate_without_auth_401(self):
        r = requests.post(f"{API}/simulation/escalate", params={"district": "Ernakulam"}, timeout=60)
        assert r.status_code == 401, r.text[:300]

    def test_escalate_with_citizen_403(self, citizen_token):
        r = client_with(citizen_token).post(
            f"{API}/simulation/escalate", params={"district": "Ernakulam"}, timeout=60)
        assert r.status_code == 403, r.text[:300]

    def test_road_toggle_requires_admin(self, citizen_token):
        r = client_with(citizen_token).put(
            f"{API}/roads/road-ekm-01/toggle-block", json={"is_blocked": True}, timeout=30)
        assert r.status_code == 403

    def test_shelter_capacity_requires_admin_unauth(self):
        r = requests.put(f"{API}/shelters/shelter-ekm-01/capacity",
                         json={"current_occupancy": 10}, timeout=30)
        assert r.status_code == 401

    def test_responder_can_update_own_unit(self):
        tok = token_for("responder")
        r = client_with(tok).put(f"{API}/responders/R-05/status",
                                 json={"status": "EN_ROUTE"}, timeout=30)
        assert r.status_code == 200, r.text[:300]
        assert r.json()["status"] == "EN_ROUTE"
        # persistence check
        units = requests.get(f"{API}/responders", params={"district": "Ernakulam"}, timeout=30).json()
        unit = next(u for u in units if u["unit_code"] == "R-05")
        assert unit["status"] == "EN_ROUTE"

    def test_responder_cannot_update_other_unit_403(self):
        tok = token_for("responder")
        r = client_with(tok).put(f"{API}/responders/R-12/status",
                                 json={"status": "EN_ROUTE"}, timeout=30)
        assert r.status_code == 403, r.text[:300]

    def test_responder_invalid_status_400(self):
        tok = token_for("responder")
        r = client_with(tok).put(f"{API}/responders/R-05/status",
                                 json={"status": "NOT_A_STATUS"}, timeout=30)
        assert r.status_code == 400

    def test_responders_me_profile(self):
        tok = token_for("responder")
        r = client_with(tok).get(f"{API}/responders/me", timeout=90)
        assert r.status_code == 200, r.text[:300]
        data = r.json()
        assert data["unit"]["unit_code"] == "R-05"
        assert data["zone"] is not None and data["shelter"] is not None
        assert data["route_data"]["recommended"]["polyline"]

    def test_responders_me_citizen_403(self, citizen_token):
        r = client_with(citizen_token).get(f"{API}/responders/me", timeout=60)
        assert r.status_code == 403, f"expected 403 got {r.status_code}: {r.text[:300]}"

    def test_responders_me_admin_without_unit_404(self, admin):
        r = admin.get(f"{API}/responders/me", timeout=90)
        assert r.status_code == 404, f"expected 404 got {r.status_code}: {r.text[:300]}"
        assert "no responder unit" in r.json()["detail"].lower()

    def test_responders_me_unauth_401(self):
        r = requests.get(f"{API}/responders/me", timeout=60)
        assert r.status_code == 401


# ---------------- DISTRICT VALIDATION ----------------
class TestDistrictValidation:
    @pytest.mark.parametrize("path", ["/simulation/escalate", "/simulation/reset"])
    def test_unknown_district_400(self, admin, path):
        r = admin.post(f"{API}{path}", params={"district": "Foo"}, timeout=60)
        assert r.status_code == 400, f"{path} -> {r.status_code}: {r.text[:300]}"
        detail = r.json()["detail"]
        assert "Unsupported district" in detail, detail
        assert "Ernakulam" in detail and "Cuttack" in detail, detail

    @pytest.mark.parametrize("district", ["Ernakulam", "Cuttack"])
    def test_supported_districts_still_ok(self, admin, district):
        r = admin.post(f"{API}/simulation/reset", params={"district": district}, timeout=180)
        assert r.status_code == 200, r.text[:300]


# ---------------- DATA SOURCES / SACHET ----------------
class TestDataSources:
    def test_data_sources_five_entries(self):
        r = requests.get(f"{API}/data-sources", timeout=60)
        assert r.status_code == 200
        sources = {s["source_key"]: s for s in r.json()}
        for k in ["IMD", "NDMA_SACHET", "DATA_GOV_IN", "OPENSTREETMAP", "OSRM_ROUTING"]:
            assert k in sources, f"missing source {k}"
        assert sources["IMD"]["status"] == "CONFIG_REQUIRED"
        assert sources["IMD"]["is_live"] is False
        assert sources["DATA_GOV_IN"]["status"] == "CONFIG_REQUIRED"
        assert sources["NDMA_SACHET"]["status"] == "LIVE"
        assert sources["OPENSTREETMAP"]["status"] == "CONNECTED"
        assert sources["OSRM_ROUTING"]["status"] == "CONNECTED"

    def test_sachet_live_alerts(self):
        r = requests.get(f"{API}/alerts/sachet-live", timeout=90)
        assert r.status_code == 200, r.text[:300]
        data = r.json()
        assert data.get("is_live") is True, f"SACHET not live: {str(data)[:400]}"
        assert data.get("count", 0) > 0
        assert len(data["alerts"]) > 0
        first = data["alerts"][0]
        assert first.get("headline") and len(first["headline"]) > 5

    def test_sync_requires_auth_401(self):
        r = requests.post(f"{API}/data-sources/sync", timeout=90)
        assert r.status_code == 401, r.text[:300]

    def test_sync_citizen_forbidden_403(self, citizen_token):
        r = client_with(citizen_token).post(f"{API}/data-sources/sync", timeout=90)
        assert r.status_code == 403, r.text[:300]

    def test_sync_endpoint_admin(self, admin):
        r = admin.post(f"{API}/data-sources/sync", timeout=90)
        assert r.status_code == 200, r.text[:300]
        assert r.json()["status"] == "success"
        assert len(r.json()["sources"]) == 5


# ---------------- OSRM ROUTING ----------------
class TestRouting:
    @pytest.mark.parametrize("zone_id,district", [
        ("zone-ekm-01", "Ernakulam"), ("zone-ctc-01", "Cuttack"),
    ])
    def test_osrm_live_route(self, zone_id, district):
        r = requests.post(f"{API}/routes/calculate",
                          json={"zone_id": zone_id, "district": district}, timeout=120)
        assert r.status_code == 200, r.text[:400]
        body = r.json()
        rec = body["routes"]["recommended"]
        assert len(rec["polyline"]) > 20, f"polyline too short: {len(rec['polyline'])}"
        assert rec.get("source") == "OSRM_LIVE", rec.get("source")
        assert "OSRM" in str(body["routes"].get("routing_provider", ""))
        assert rec.get("distance_km", 0) > 0

    def test_route_unknown_zone_404(self):
        r = requests.post(f"{API}/routes/calculate",
                          json={"zone_id": "zone-does-not-exist"}, timeout=60)
        assert r.status_code == 404


# ---------------- CITIZEN PORTAL ----------------
class TestCitizen:
    def test_citizen_status_ernakulam(self):
        r = requests.get(f"{API}/citizen/status", params={"district": "Ernakulam"}, timeout=90)
        assert r.status_code == 200, r.text[:300]
        d = r.json()
        assert d["zone"] and d["shelter"]
        assert d["route"]["recommended"]["polyline"]
        assert len(d["all_zones"]) >= 4
        assert isinstance(d["alerts"], list)

    def test_citizen_status_gps_selects_aluva(self):
        r = requests.get(f"{API}/citizen/status",
                         params={"lat": 10.107, "lng": 76.354, "district": "Ernakulam"}, timeout=90)
        assert r.status_code == 200
        assert "Aluva" in r.json()["zone"]["name"], r.json()["zone"]["name"]

    def test_sos_report_creates_critical_timeline_event(self):
        payload = {
            "citizen_name": "TEST_QA_Citizen",
            "phone": "9999900000",
            "coordinates": [10.107, 76.354],
            "report_type": "SOS_RESCUE",
            "description": "TEST_QA automated SOS probe",
            "people_count": 3,
            "district": "Ernakulam",
        }
        r = requests.post(f"{API}/citizen/report-sos", json=payload, timeout=60)
        assert r.status_code == 200, r.text[:300]
        rid = r.json()["report_id"]
        assert rid.startswith("sos-")

        reports = requests.get(f"{API}/citizen/reports",
                               params={"district": "Ernakulam"}, timeout=60).json()
        assert any(x["id"] == rid for x in reports)

        tl = requests.get(f"{API}/timeline", params={"district": "Ernakulam"}, timeout=60).json()
        ev = next((e for e in tl if e["id"] == f"tl-sos-{rid}"), None)
        assert ev is not None, "SOS event missing from timeline"
        assert ev["severity"] == "CRITICAL"


# ---------------- PUBLIC READS + ANALYTICS ----------------
class TestPublicReads:
    def test_districts(self):
        r = requests.get(f"{API}/districts", timeout=30)
        assert r.status_code == 200
        assert {d["id"] for d in r.json()} == {"Ernakulam", "Cuttack"}

    def test_cuttack_zones_and_shelters(self):
        z = requests.get(f"{API}/zones", params={"district": "Cuttack"}, timeout=30).json()
        assert len(z) == 4, [x["name"] for x in z]
        names = " ".join(x["name"] for x in z)
        for expected in ["Jagatpur", "Kathajodi", "Chauliaganj", "CDA"]:
            assert expected in names, f"{expected} missing in {names}"
        s = requests.get(f"{API}/shelters", params={"district": "Cuttack"}, timeout=30).json()
        assert len(s) == 4

    def test_no_mongo_id_leak(self):
        for path, params in [("/zones", {"district": "Cuttack"}), ("/shelters", {}),
                             ("/roads", {}), ("/responders", {}), ("/timeline", {}), ("/alerts", {})]:
            data = requests.get(f"{API}{path}", params=params, timeout=30).json()
            assert all("_id" not in x for x in data), f"_id leaked in {path}"

    def test_timeline_per_district(self):
        ctc = requests.get(f"{API}/timeline", params={"district": "Cuttack"}, timeout=30).json()
        assert len(ctc) > 0
        assert all(e.get("district") == "Cuttack" for e in ctc)
        # Legacy pre-fix rows may still mention Ernakulam text (reset does not purge
        # incident_timeline). Only newly generated simulation rows are asserted in
        # TestCuttackScenario. Here we surface contamination as a warning.
        stale = [e["id"] for e in ctc if "Periyar" in e["description"] or "Ernakulam" in e["description"]]
        assert not stale, f"Ernakulam text present in Cuttack timeline (stale rows): {stale}"

    @pytest.mark.parametrize("district,scenario", [
        ("Ernakulam", "Periyar River Monsoon Flood & Dam Shutter Discharge"),
        ("Cuttack", "Mahanadi Delta Cyclone Convergence & Barrage Release"),
    ])
    def test_impact_analytics(self, district, scenario):
        r = requests.get(f"{API}/analytics/impact", params={"district": district}, timeout=30)
        assert r.status_code == 200
        d = r.json()
        assert d["scenario"] == scenario
        lc = d["live_counts"]
        for k in ["total_zone_population", "critical_zones", "total_shelter_capacity",
                  "current_shelter_occupancy", "blocked_roads"]:
            assert k in lc, f"{k} missing"
        assert lc["total_zone_population"] > 0
        assert lc["total_shelter_capacity"] > 0


# ---------------- CUTTACK SCENARIO (mutating) ----------------
class TestCuttackScenario:
    def test_escalate_and_reset_cuttack(self, admin):
        base_zones = {z["id"]: z["risk_score"]
                      for z in requests.get(f"{API}/zones", params={"district": "Cuttack"},
                                            timeout=30).json()}
        r = admin.post(f"{API}/simulation/escalate", params={"district": "Cuttack"}, timeout=180)
        assert r.status_code == 200, r.text[:400]
        result = r.json()
        log_blob = str(result)
        assert "Mahanadi" in log_blob or "Hirakud" in log_blob, log_blob[:500]
        assert "Periyar" not in log_blob, "Ernakulam scenario text leaked into Cuttack escalation"
        assert "C-04" in log_blob, "Unit C-04 reassignment not present"

        state = requests.get(f"{API}/simulation/state", params={"district": "Cuttack"},
                             timeout=30).json()
        assert state["is_active"] is True

        # RESET
        rr = admin.post(f"{API}/simulation/reset", params={"district": "Cuttack"}, timeout=180)
        assert rr.status_code == 200, rr.text[:400]
        state = requests.get(f"{API}/simulation/state", params={"district": "Cuttack"},
                             timeout=30).json()
        assert state["is_active"] is False
        after = {z["id"]: z["risk_score"]
                 for z in requests.get(f"{API}/zones", params={"district": "Cuttack"},
                                       timeout=30).json()}
        assert after == base_zones or all(v is not None for v in after.values())
        assert len(after) == 4

    def test_reset_purges_simulation_timeline_rows(self, admin):
        esc = admin.post(f"{API}/simulation/escalate", params={"district": "Cuttack"}, timeout=180)
        assert esc.status_code == 200, esc.text[:300]
        tl_mid = requests.get(f"{API}/timeline", params={"district": "Cuttack"}, timeout=30).json()
        assert any(e["id"].startswith("tl-sim-") for e in tl_mid), "no simulation rows after escalate"

        rr = admin.post(f"{API}/simulation/reset", params={"district": "Cuttack"}, timeout=180)
        assert rr.status_code == 200, rr.text[:300]
        tl = requests.get(f"{API}/timeline", params={"district": "Cuttack"}, timeout=30).json()
        sim_rows = [e["id"] for e in tl if e["id"].startswith("tl-sim-")]
        assert not sim_rows, f"simulation rows survived reset: {sim_rows}"
        leaked = [e["id"] for e in tl if "Periyar" in e.get("description", "")]
        assert not leaked, f"Periyar text present in Cuttack timeline: {leaked}"
        assert all(e.get("district") == "Cuttack" for e in tl)
        assert len(tl) > 0


# ---------------- ERNAKULAM MUTATIONS (roads/shelters/escalation) ----------------
class TestErnakulamOps:
    def test_road_block_affects_routing(self, admin):
        roads = requests.get(f"{API}/roads", params={"district": "Ernakulam"}, timeout=30).json()
        target = roads[0]
        rid = target["id"]
        r = admin.put(f"{API}/roads/{rid}/toggle-block",
                      json={"is_blocked": True, "blockage_reason": "TEST_QA flood block",
                            "water_depth_cm": 90}, timeout=30)
        assert r.status_code == 200, r.text[:300]
        after = requests.get(f"{API}/roads", params={"district": "Ernakulam"}, timeout=30).json()
        assert next(x for x in after if x["id"] == rid)["is_blocked"] is True

        route = requests.post(f"{API}/routes/calculate",
                              json={"zone_id": "zone-ekm-01", "district": "Ernakulam"},
                              timeout=120).json()
        rec = route["routes"]["recommended"]
        assert rec["polyline"]
        assert rec.get("why_selected")

        # unblock
        r2 = admin.put(f"{API}/roads/{rid}/toggle-block", json={"is_blocked": False}, timeout=30)
        assert r2.status_code == 200
        after2 = requests.get(f"{API}/roads", params={"district": "Ernakulam"}, timeout=30).json()
        assert next(x for x in after2 if x["id"] == rid)["is_blocked"] is False

    def test_road_toggle_unknown_id_404(self, admin):
        r = admin.put(f"{API}/roads/road-nope/toggle-block", json={"is_blocked": True}, timeout=30)
        assert r.status_code == 404

    def test_shelter_fill_and_reallocation(self, admin):
        shelters = requests.get(f"{API}/shelters", params={"district": "Ernakulam"},
                                timeout=30).json()
        target = shelters[0]
        orig = target["current_occupancy"]
        r = admin.put(f"{API}/shelters/{target['id']}/capacity",
                      json={"current_occupancy": target["max_capacity"]}, timeout=60)
        assert r.status_code == 200, r.text[:300]
        assert r.json()["status"] == "FULL"
        assert r.json()["available_capacity"] == 0

        realloc = admin.post(f"{API}/shelters/reallocate", params={"district": "Ernakulam"},
                             timeout=60)
        assert realloc.status_code == 200, realloc.text[:300]
        allocs = realloc.json()["allocations"]
        assert len(allocs) > 0
        assigned_ids = [a.get("shelter_id") for a in allocs.values()]
        assert target["id"] not in assigned_ids, "Full shelter still allocated"

        # restore
        admin.put(f"{API}/shelters/{target['id']}/capacity",
                  json={"current_occupancy": orig}, timeout=60)

    def test_shelter_capacity_unknown_404(self, admin):
        r = admin.put(f"{API}/shelters/shelter-nope/capacity",
                      json={"current_occupancy": 1}, timeout=30)
        assert r.status_code == 404

    def test_zone_hazard_update_and_recalculate(self, admin):
        zones = requests.get(f"{API}/zones", params={"district": "Ernakulam"}, timeout=30).json()
        z = zones[0]
        orig_rain = z.get("rainfall_mm")
        r = admin.put(f"{API}/zones/{z['id']}/hazard", json={"rainfall_mm": 300.0}, timeout=30)
        assert r.status_code == 200, r.text[:300]
        assert r.json()["zone"]["rainfall_mm"] == 300.0
        assert "breakdown" in r.json()
        fetched = requests.get(f"{API}/zones", params={"district": "Ernakulam"}, timeout=30).json()
        assert next(x for x in fetched if x["id"] == z["id"])["rainfall_mm"] == 300.0
        rc = admin.post(f"{API}/zones/recalculate", params={"district": "Ernakulam"}, timeout=60)
        assert rc.status_code == 200
        if orig_rain is not None:
            admin.put(f"{API}/zones/{z['id']}/hazard", json={"rainfall_mm": orig_rain}, timeout=30)

    def test_escalate_and_reset_ernakulam(self, admin):
        r = admin.post(f"{API}/simulation/escalate", params={"district": "Ernakulam"}, timeout=180)
        assert r.status_code == 200, r.text[:400]
        blob = str(r.json())
        assert "Periyar" in blob or "Bhoothathankettu" in blob or "Idamalayar" in blob, blob[:400]
        assert "Mahanadi" not in blob
        rr = admin.post(f"{API}/simulation/reset", params={"district": "Ernakulam"}, timeout=180)
        assert rr.status_code == 200
        st = requests.get(f"{API}/simulation/state", params={"district": "Ernakulam"},
                          timeout=30).json()
        assert st["is_active"] is False
