# RAKSHA — Dynamic Multi-Hazard Evacuation & Emergency Response Platform

**Smart India Hackathon 2026 Prototype — Team Samaadhaan**

> **"Don't plan once. Replan as the disaster changes."**

RAKSHA is a disaster-response decision-support platform designed to help authorities, field responders, and citizens make safer decisions as disaster conditions evolve.

Instead of generating a single evacuation plan, RAKSHA continuously connects changing disaster information with changing operational decisions:

```text
Official / Available Data
          ↓
     Hazard State
          ↓
    Dynamic Risk
          ↓
    Zone Priority
          ↓
   Shelter Allocation
          ↓
 Hazard-Aware Routing
          ↓
 Coordinated Response
          ↓
       REPLAN
          ↺
```

---

## 🚨 Core Innovation — Continuous Dynamic Replanning

Traditional evacuation plans are often prepared in advance and may become outdated when conditions change.

RAKSHA continuously reassesses the operational state of a disaster scenario.

When new information changes the situation, the system can:

1. Recalculate zone risk.
2. Re-rank affected zones by priority.
3. Reassess shelter suitability and capacity.
4. Identify blocked or unsafe roads.
5. Select an alternative evacuation route.
6. Update responder assignments.
7. Provide updated information to citizens.

### Example

```text
Route A is safe
      ↓
Water level rises
      ↓
Route A becomes unsafe
      ↓
Risk is recalculated
      ↓
Shelter suitability is reassessed
      ↓
Alternative route is generated
      ↓
Responders and citizens receive updated information
```

**RAKSHA does not simply find the shortest route — it evaluates routes in the context of disaster conditions.**

---

# 🏛️ Operational Portals

| Portal | Intended User | Purpose |
|---|---|---|
| **Citizen Safety Portal** | Citizens / Evacuees | Location-based safety status, evacuation guidance, shelter recommendation, safer route and SOS |
| **Control Room** | Disaster-management authorities | Situation monitoring, risk prioritization, shelters, roads, responders, incidents and replanning |
| **Field Responder Console** | Response teams | Assigned zone, affected population, shelter, route, unit status and field updates |
| **Data Sources** | Operators / Evaluators | Monitor government/public data-source availability and integration status |
| **Impact Analysis** | Evaluators | Compare a static evacuation plan with RAKSHA's continuous replanning approach |

---

# 🧠 Decision Engines

RAKSHA's decision layer is implemented through dedicated backend modules.

### Dynamic Risk Engine

The current prototype uses a transparent weighted risk model:

```text
Risk =
0.35 × Hazard
+ 0.25 × Exposure
+ 0.15 × Vulnerability
+ 0.15 × Time-to-Impact
+ 0.10 × Infrastructure Risk
```

Risk tiers:

```text
CRITICAL ≥ 75
HIGH     ≥ 50
MEDIUM   ≥ 25
LOW      < 25
```

These weights are **prototype assumptions** and require calibration and validation for real-world deployment.

### Shelter Allocation Engine

Shelters are evaluated using factors such as:

- Available capacity
- Occupancy
- Distance
- Safety
- Accessibility
- Medical support
- Suitability for affected populations

> **Safe and feasible shelter > merely nearest shelter**

### Hazard-Aware Routing Engine

RAKSHA uses road-following routes from **OSRM** and applies disaster-specific evaluation on top of them.

Routes can be penalized or rejected when they:

- Pass through blocked roads
- Pass through high-risk areas
- Become affected by flooding
- Become operationally unavailable

### Replanning Engine

The replanning engine connects the individual decision components:

```text
Hazard Change
     ↓
Risk Recalculation
     ↓
Priority Update
     ↓
Shelter Reassessment
     ↓
Road / Route Evaluation
     ↓
Responder Reassignment
     ↓
Updated Operational State
```

---

# 🗺️ GIS & Routing

RAKSHA uses:

- **OpenStreetMap** — geographic and road-network data
- **Leaflet** — interactive GIS visualization
- **React-Leaflet** — Leaflet integration with React
- **OSRM** — road-following route calculation

The important distinction is:

> **OSRM calculates routes. RAKSHA decides which route is appropriate based on disaster conditions.**

---

# 🌐 Government & Public Data

RAKSHA is designed to work with official/public information sources.

### NDMA SACHET

Provides a pathway for receiving official disaster alerts through the SACHET/CAP ecosystem.

### IMD

The architecture supports integration with IMD weather, rainfall, warning and forecast information where the required authorization and credentials are available.

### data.gov.in

Government datasets and APIs can be integrated where appropriate.

### Data Integrity

RAKSHA explicitly distinguishes between:

```text
LIVE
CONFIGURATION REQUIRED
LAST SYNC
SIMULATION
```

The system does **not** present unavailable or simulated information as live government telemetry.

---

# 🗄️ Technology Stack

## Frontend

- React.js
- React Router
- Tailwind CSS
- Leaflet
- React-Leaflet
- Axios
- Lucide React

## Backend

- Python
- FastAPI
- Pydantic
- Motor
- JWT authentication
- bcrypt

## Database

- MongoDB Atlas

## GIS / Routing

- OpenStreetMap
- Leaflet
- OSRM

## Deployment

```text
Frontend  → Vercel
Backend   → Render
Database  → MongoDB Atlas
```

---

# 🏗️ System Architecture

```text
┌──────────────────────────────────────────────────────┐
│                  DATA & USERS                        │
│                                                      │
│ SACHET │ IMD │ data.gov.in │ OSM │ Citizens │       │
│                                      Responders │    │
│                                      Control Room   │
└─────────────────────────┬────────────────────────────┘
                          ↓
┌──────────────────────────────────────────────────────┐
│                  REACT FRONTEND                      │
│                                                      │
│ Citizen │ Control Room │ Responder │ Data │ Analysis │
└─────────────────────────┬────────────────────────────┘
                          ↓
┌──────────────────────────────────────────────────────┐
│                  FASTAPI BACKEND                     │
│                                                      │
│ Authentication │ Zones │ Shelters │ Roads │ Alerts  │
│ Responders │ Incidents │ Simulation │ Analytics     │
└─────────────────────────┬────────────────────────────┘
                          ↓
┌──────────────────────────────────────────────────────┐
│              DECISION & INTELLIGENCE                 │
│                                                      │
│ Risk Engine │ Shelter Engine │ Routing Engine       │
│ Replanning Engine │ Simulation                      │
└─────────────────────────┬────────────────────────────┘
                          ↓
┌──────────────────────────────────────────────────────┐
│                  MONGODB ATLAS                       │
│                                                      │
│ Zones │ Shelters │ Roads │ Alerts │ Responders      │
│ Citizen Reports │ Routes │ Simulation State         │
└──────────────────────────────────────────────────────┘
```

---

# 🔐 Authentication & Security

RAKSHA uses role-based access control.

Current roles include:

- `admin`
- `responder`
- `citizen`

Security mechanisms include:

- JWT authentication
- bcrypt password hashing
- Role-based authorization
- Environment-based secrets
- Backend API protection
- Input validation

Secrets and API credentials are kept on the backend/environment rather than exposed through the frontend.

---

# 🧪 Controlled Simulation

Because disaster conditions are difficult to reproduce safely in a prototype environment, RAKSHA includes a clearly labelled **Controlled Simulation Mode**.

A demonstration can follow:

```text
BASELINE
   ↓
ESCALATE HAZARD
   ↓
RECALCULATE RISK
   ↓
BLOCK ROADS
   ↓
REASSESS SHELTERS
   ↓
REROUTE
   ↓
REASSIGN RESPONDER
```

Simulation outputs are **demonstration results, not field measurements or real emergency dispatch decisions.**

---

# 📍 Current Prototype Scenario

The primary prototype scenario is based around:

**Ernakulam & Periyar River Basin**

with a focus on:

- Flooding
- Extreme rainfall
- Dynamic evacuation
- Hazard-aware routing
- Shelter allocation
- Responder coordination

The prototype uses seeded/configured operational data for its demonstration scenarios.

---

# 📊 Validation

The latest recorded backend regression test suite reports:

```text
53 / 53 tests passed
```

Tests cover areas including:

- Authentication and RBAC
- Routing
- Shelter reallocation
- Dynamic simulation
- SACHET handling
- Data-source status
- Responder-related workflows

Frontend behaviour is not represented by this backend-only regression count.

---

# ⚠️ Prototype Limitations

RAKSHA is currently a **prototype decision-support platform**.

It is not:

- A replacement for disaster-management authorities
- An autonomous emergency dispatch system
- A guaranteed disaster prediction system
- A replacement for official government alerts
- A fully validated real-world disaster-response system
- A nationwide live monitoring platform

Some integrations require credentials or authorization, and several operational values in the prototype are seeded or simulated.

---

# 🚀 Future Scope

Potential production extensions include:

- Validated flood and hazard models
- Broader official government integrations
- Automatic disaster-event ingestion
- Dynamic disaster creation
- Shelter operator management portal
- Enhanced responder coordination
- Low-connectivity / edge deployment
- Cached maps and operational state
- Satellite imagery for situational awareness
- Authorized emergency notification infrastructure
- Population movement and shelter-demand prediction
- Mobile-network risk/connectivity intelligence

These are future capabilities unless explicitly integrated and validated.

---

# 💻 Local Development

### Backend

```bash
cd backend

python -m venv venv
source venv/bin/activate

pip install -r requirements.txt

uvicorn server:app --host 0.0.0.0 --port 8001 --reload
```

### Frontend

```bash
cd frontend

yarn install
yarn start
```

The frontend requires the backend URL to be configured through:

```text
REACT_APP_BACKEND_URL
```

Backend secrets and API credentials should be configured through environment variables.

---

# 🌍 Deployment

The current prototype is deployed as:

```text
React Frontend
      ↓
    Vercel
      ↓
FastAPI Backend
      ↓
   Render
      ↓
MongoDB Atlas
```

---

# 👥 Team

**Team Samaadhaan**

**Smart India Hackathon 2026**

**Problem Statement:** SIH26206  
**Institute Code:** U-0800

---

## RAKSHA in One Sentence

> **RAKSHA connects changing disaster information to changing decisions — continuously reassessing risk, shelters, routes and response priorities as the situation evolves.**

---

## License

This project is a Smart India Hackathon 2026 prototype developed by Team Samaadhaan.
