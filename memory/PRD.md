# NIRVANA — Dynamic Multi-Hazard Evacuation & Emergency Response Platform

## Problem Statement (as delivered)
Real disaster decision-support system for India that converts official disaster/weather
information into: Official Data → Hazard State → Risk Score → Zone Priority →
Shelter Allocation → Safe Route → Dynamic Replanning → Alerts.
Competition prototype for Smart India Hackathon. Every important dashboard value
must come from backend state, not static UI mockup.

## User Personas
1. **Control Room / Admin** — SDMA operators triggering escalations, monitoring the GIS.
2. **Field Responder** — NDRF/ODRAF units receiving hazard-aware missions.
3. **Citizen** — public in affected zones needing safe shelter directions & SOS.

## Core Requirements (locked)
- FastAPI + MongoDB (system-mandated; user asked Postgres but we use MongoDB).
- React (JavaScript, not TypeScript) + Tailwind + Leaflet.
- JWT auth with role-based access control.
- Ernakulam & Cuttack seeded scenarios.
- No fabricated "LIVE" government data — clearly labelled CONFIG_REQUIRED/UNAVAILABLE.
- Simulation mode always clearly labelled.

## Implemented (2026-02)
### Backend (`/app/backend/`)
- `server.py` — FastAPI routes with `/api` prefix. Fail-fast if `MONGO_URL/DB_NAME/JWT_SECRET` missing.
  - RBAC via `require_role`; brute-force lockout (5 failures → 423, 5 min window, in-memory).
  - District validation (`SUPPORTED_DISTRICTS = {Ernakulam, Cuttack}`) on state-changing endpoints.
- `auth.py` — bcrypt hashes, HS256 JWT (12h access, 7d refresh), HttpOnly cookies + Bearer header.
- `seed_data.py` — Ernakulam (5 zones, 4 shelters, 4 roads, 3 responders) + Cuttack (4 zones, 4 shelters, 4 roads, 2 responders). Both districts seeded on startup (idempotent user upsert).
- `risk_engine.py` — transparent weighted formula: `0.35·Hazard + 0.25·Exposure + 0.15·Vulnerability + 0.15·TimeImpact + 0.10·InfraRisk`.
- `shelter_engine.py` — suitability scoring (proximity, capacity, safety, medical).
- `routing_engine.py` — real road-following routes via **OSRM public API** (`router.project-osrm.org`). Falls back to straight-line if OSRM is unreachable, flagged in response.
- `replanning_engine.py` — district-aware `SCENARIOS`; escalation writes to zones/shelters/roads/responders/timeline; reset purges simulation rows but preserves citizen SOS.
- `gov_adapters.py` — live **NDMA SACHET RSS/CAP** fetch via httpx + feedparser. Reports IMD / data.gov.in as `CONFIG_REQUIRED` when API keys are absent (never fabricated).

### Frontend (`/app/frontend/src/`)
- `context/AuthContext.js` — axios interceptor auto-attaches JWT.
- `context/DistrictContext.js` — surfaces `lastError` for UI banners; persists chosen district in localStorage.
- `components/InteractiveGisMap.js` — Leaflet map with color-tiered zone polygons, shelter markers, road polylines, route polylines, responder markers.
- `pages/CitizenPortal.js` — GPS auto-detect with accuracy circle, mini live map showing citizen + shelter + OSRM route, SOS modal, error banner.
- `pages/ControlRoom.js` — SDMA HUD with zone tabs, shelter tabs, roads (toggle blockage), live map, timeline, route inspector, escalate/reset buttons, error banner.
- `pages/FieldResponder.js` — status buttons (AVAILABLE/EN_ROUTE/ON_SCENE/EVACUATING/COMPLETED), assigned zone+shelter, hazard-aware route, hazard-report form, error banner.
- `pages/DataSources.js` — status table + **live SACHET alerts panel** parsed from public RSS.
- `pages/ImpactAnalysis.js` — before/after comparison with live per-district counts.
- `pages/PortalSelector.js`, `pages/Login.js`.

### Live external integrations (no keys required)
- **OSRM** — routing (100+ waypoints per route, follows real roads).
- **NDMA SACHET RSS** — real CAP alerts from `sachet.ndma.gov.in`.
- **OpenStreetMap** — tiles.

### Config required (documented in Data Sources UI)
- IMD (needs `IMD_API_KEY` + `IMD_API_BASE_URL` in `backend/.env`).
- data.gov.in (needs `DATA_GOV_API_KEY`).

## Prioritized Backlog

### P1
- Persist login lockout counters in MongoDB so they survive multi-worker deployments.
- Real IMD API integration (blocked on official credentials).
- Additional hazard types wired end-to-end (cyclone/wildfire/landslide currently share architecture but only flood is fully demoed).

### P2
- Native push notifications (currently in-app only).
- Multi-district user roles (a user can currently only belong to one district).
- Split `server.py` into per-domain routers (auth / zones / shelters / roads / simulation).
