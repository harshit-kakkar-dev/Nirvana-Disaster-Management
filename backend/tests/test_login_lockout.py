"""Brute-force lockout tests (run LAST — locks accounts for 5 minutes).

Run with: pytest /app/backend/tests/test_login_lockout.py -p no:randomly
Then: sudo supervisorctl restart backend  (clears the in-memory counters)
"""
import os
import uuid

import pytest
import requests
from dotenv import dotenv_values

frontend_env = dotenv_values("/app/frontend/.env")
base_url = os.environ.get("REACT_APP_BACKEND_URL") or frontend_env.get("REACT_APP_BACKEND_URL")
if not base_url:
    raise RuntimeError("REACT_APP_BACKEND_URL is missing")
API = f"{base_url.rstrip('/')}/api"

ADMIN = {"email": "admin@nirvana.gov.in", "password": "AdminPassword@123"}
RESPONDER = {"email": "responder@nirvana.gov.in", "password": "ResponderPass@123"}


def _login(email, password):
    return requests.post(f"{API}/auth/login", json={"email": email, "password": password}, timeout=30)


class TestBruteForceLockout:
    """POST /api/auth/login lockout after LOGIN_MAX_ATTEMPTS=5"""

    def test_lockout_on_throwaway_user(self):
        email = f"test_lock_{uuid.uuid4().hex[:8]}@example.com"
        reg = requests.post(f"{API}/auth/register", json={
            "email": email, "password": "GoodPass@123", "name": "TEST_Lock", "role": "citizen",
        }, timeout=30)
        assert reg.status_code == 200, reg.text[:300]

        codes = [_login(email, "WrongPass@000").status_code for _ in range(5)]
        assert codes == [401] * 5, codes

        r6 = _login(email, "WrongPass@000")
        assert r6.status_code == 423, f"expected 423 got {r6.status_code}: {r6.text[:300]}"
        detail = r6.json()["detail"]
        assert "temporarily locked" in detail.lower(), detail
        assert "Retry in" in detail, detail

        # even the CORRECT password is refused while locked
        r_ok = _login(email, "GoodPass@123")
        assert r_ok.status_code == 423, f"lock bypassed with valid password: {r_ok.status_code}"

    def test_lockout_admin_and_isolation(self):
        codes = [_login(ADMIN["email"], "WrongPass@000").status_code for _ in range(5)]
        assert codes == [401] * 5, codes
        r6 = _login(ADMIN["email"], "WrongPass@000")
        assert r6.status_code == 423, f"expected 423 got {r6.status_code}: {r6.text[:300]}"
        assert "temporarily locked" in r6.json()["detail"].lower()

        # different account is unaffected
        other = _login(RESPONDER["email"], RESPONDER["password"])
        assert other.status_code == 200, f"responder locked out too: {other.status_code} {other.text[:200]}"
        assert other.json()["role"] == "responder"


class TestRestartClearsLockAndReseeds:
    """Restart clears in-memory counters; demo users are upserted idempotently."""

    def test_restart_recovers_admin_login(self):
        import subprocess
        import time
        out = subprocess.run(["sudo", "supervisorctl", "restart", "backend"],
                             capture_output=True, text=True, timeout=120)
        assert out.returncode == 0, out.stderr[-400:]
        deadline = time.time() + 90
        last = None
        while time.time() < deadline:
            try:
                last = _login(ADMIN["email"], ADMIN["password"])
                if last.status_code == 200:
                    break
            except requests.RequestException:
                pass
            time.sleep(3)
        assert last is not None and last.status_code == 200, (
            f"admin login still failing after restart: {last.status_code if last else 'no resp'}"
        )
        assert last.json()["role"] == "admin"

    @pytest.mark.parametrize("email,password,role", [
        (ADMIN["email"], ADMIN["password"], "admin"),
        (RESPONDER["email"], RESPONDER["password"], "responder"),
        ("citizen@nirvana.gov.in", "CitizenPass@123", "citizen"),
    ])
    def test_demo_accounts_authenticate_after_restart(self, email, password, role):
        r = _login(email, password)
        assert r.status_code == 200, r.text[:300]
        assert r.json()["role"] == role
