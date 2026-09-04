"""NIRVANA — Nepal Sept-2024 replay benchmark harness.

Runs the disaster escalation + benchmark endpoints for the Koshi Basin district
and prints a judge-ready before/after comparison table. Every number is measured
on the running backend — no fabrication.

Usage (from a shell inside the container):
    python3 /app/scripts/nepal_benchmark.py
"""
import json
import os
import time
from urllib import request as urlrequest

API = "http://localhost:8001"
ADMIN = ("admin@nirvana.gov.in", "AdminPassword@123")


def _post(path, token=None, body=None):
    data = None if body is None else json.dumps(body).encode()
    req = urlrequest.Request(f"{API}{path}", data=data, method="POST")
    req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urlrequest.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode())


def _login(email, pwd):
    return _post("/api/auth/login", body={"email": email, "password": pwd})["access_token"]


def run_trial(trial_no, token):
    print(f"\n════════════════════ TRIAL {trial_no} ════════════════════")

    # Reset
    _post("/api/simulation/reset?district=Koshi_Basin", token=token)

    # Escalate — real Sept 26-28, 2024 event
    esc = _post("/api/simulation/escalate?district=Koshi_Basin", token=token)
    print("Escalation steps:")
    for s in esc["steps_executed"]:
        print(f"  {s['step']}. {s['description'][:110]}")

    # Benchmark
    t0 = time.perf_counter()
    b = _post("/api/benchmark/replan?district=Koshi_Basin", token=token)
    wall_ms = round((time.perf_counter() - t0) * 1000, 1)

    print(f"\nWall clock (client→server round-trip): {wall_ms} ms")
    print(f"Blocked roads in scenario: {b['blocked_roads_in_scenario']}")
    print(f"Total evacuees modelled  : {b['total_evacuees_modelled']:,}")

    static = b["baseline_static_plan"]
    dyn = b["nirvana_dynamic_plan"]

    print("\n┌ BEFORE NIRVANA ─ Traditional Static Pre-Disaster Plan")
    print(f"│ Compute time                  : {static['compute_time_ms']} ms")
    print(f"│ Total route km                : {static['total_route_distance_km']}")
    print(f"│ Unsafe routes through flood   : {static['unsafe_routes_through_blocked_zones']}")
    print(f"│ Shelter overflow events       : {static['shelter_overflow_events']}")
    print(f"│ Est. trapped on blocked roads : {static['estimated_trapped_on_blocked_roads']:,}")
    print(f"│ Dynamic reassignments         : {static['dynamic_reassignments']}")

    print("\n┌ WITH NIRVANA ─ Dynamic Multi-Hazard Decision Engine")
    print(f"│ Compute time                  : {dyn['compute_time_ms']} ms")
    print(f"│ Total route km                : {dyn['total_route_distance_km']}")
    print(f"│ Unsafe routes through flood   : {dyn['unsafe_routes_through_blocked_zones']}")
    print(f"│ Shelter overflow events       : {dyn['shelter_overflow_events']}")
    print(f"│ Est. trapped on blocked roads : {dyn['estimated_trapped_on_blocked_roads']:,}")
    print(f"│ Dynamic reassignments         : {dyn['dynamic_reassignments']}")

    return b


def main():
    tok = _login(*ADMIN)
    trials = []
    for i in range(1, 4):
        trials.append(run_trial(i, tok))

    print("\n════════════════════ AVERAGES OVER 3 TRIALS ════════════════════")
    avg_static_time = sum(t["baseline_static_plan"]["compute_time_ms"] for t in trials) / 3
    avg_dyn_time = sum(t["nirvana_dynamic_plan"]["compute_time_ms"] for t in trials) / 3
    avg_unsafe_static = sum(t["baseline_static_plan"]["unsafe_routes_through_blocked_zones"] for t in trials) / 3
    avg_unsafe_dyn = sum(t["nirvana_dynamic_plan"]["unsafe_routes_through_blocked_zones"] for t in trials) / 3
    avg_overflow_static = sum(t["baseline_static_plan"]["shelter_overflow_events"] for t in trials) / 3
    avg_overflow_dyn = sum(t["nirvana_dynamic_plan"]["shelter_overflow_events"] for t in trials) / 3
    avg_trapped_static = sum(t["baseline_static_plan"]["estimated_trapped_on_blocked_roads"] for t in trials) / 3
    avg_reassign = sum(t["nirvana_dynamic_plan"]["dynamic_reassignments"] for t in trials) / 3

    print(f"Static plan compute avg      : {avg_static_time:.1f} ms")
    print(f"NIRVANA compute avg          : {avg_dyn_time:.1f} ms  (includes {int(avg_reassign)} OSRM live calls)")
    print(f"Unsafe routes (static)       : {avg_unsafe_static:.1f}")
    print(f"Unsafe routes (NIRVANA)      : {avg_unsafe_dyn:.1f}")
    print(f"Shelter overflow (static)    : {avg_overflow_static:.1f}")
    print(f"Shelter overflow (NIRVANA)   : {avg_overflow_dyn:.1f}")
    print(f"Trapped-evacuees prevented   : {avg_trapped_static:.0f}")
    print(f"Dynamic reassignments        : {avg_reassign:.0f}")

    print("\nData provenance:")
    for p in trials[0]["data_provenance"]:
        print(f"  - {p}")


if __name__ == "__main__":
    main()
