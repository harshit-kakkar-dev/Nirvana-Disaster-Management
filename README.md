# NIRVANA — Dynamic Multi-Hazard Evacuation & Emergency Response Platform
**Smart India Hackathon 2026 Prototype**

> *"Don't plan once. Replan as the disaster changes."*

NIRVANA is a real-time, multi-hazard decision-support platform that continuously converts official government disaster and meteorological intelligence into a live decision loop:

```
Official Data → Hazard State → Dynamic Risk → Zone Priority → Shelter Allocation → Hazard-Aware Safe Route → Continuous Replanning → Alerts
```

---

## 🚀 Key Innovation: Dynamic Replanning Engine

Standard disaster emergency plans are static blueprints that fail when riverbanks flood, bridges collapse, or shelters overflow. NIRVANA features a **real-time backend decision engine** that recalculates:
1. **Dynamic Risk Score:** Transparent weighted formula combining hazard severity, population exposure, vulnerability elevation, and time-to-impact.
2. **Dynamic Zone Re-ranking:** Automatically upgrades zones to `CRITICAL`, `HIGH`, `MEDIUM`, or `LOW`.
3. **Dynamic Shelter Re-allocation:** Re-routes evacuees when primary shelters exceed capacity.
4. **Hazard-Aware Safe Routing:** Re-routes vehicles around submerged/blocked roads to elevated high-ground corridors.

---

## 🏛 Portals & Role-Based Access

| Portal | Intended User | Key Capabilities |
|---|---|---|
| **Control Room Command Center** | SDMA / DDMA Authorities | Interactive GIS Leaflet map, automated risk rankings, shelter capacity manager, road blockage controls, 1-click disaster escalation simulation, live incident timeline. |
| **Field Responder Console** | NDRF / SDRF / Fire Units | Live unit status dispatcher (`AVAILABLE`, `EN_ROUTE`, `ON_SCENE`, `EVACUATING`, `COMPLETED`), assigned zone & shelter, hazard-filtered safe turn-by-turn routing, road submergence reporter. |
| **Citizen Safety Portal** | Public & Evacuees | Mobile-first GPS auto-location with manual zone fallback, safety advice badge, nearest verified safe shelter with live available beds, step-by-step route directions, SOS emergency rescue request form. |
| **Data Sources & Integrity Hub** | Auditors & Judges | Real-time status for IMD, NDMA SACHET, and data.gov.in. Adheres to strict Anti-Fake policy (missing keys flag `CONFIG REQUIRED` without fabricating fake data). |
| **Impact Analysis** | SIH Evaluation | Controlled prototype simulation comparing Traditional Static Plans vs NIRVANA Dynamic Continuous Replanning. |

---

## 🔑 Demo Credentials for Judges

| Role | Email | Password |
|---|---|---|
| **Control Room (Admin)** | `admin@nirvana.gov.in` | `AdminPassword@123` |
| **Field Responder (Unit R-05)** | `responder@nirvana.gov.in` | `ResponderPass@123` |
| **Citizen Portal** | `citizen@nirvana.gov.in` | `CitizenPass@123` |

---

## ⚡ Quick Start & Installation

### Backend Setup (FastAPI + Python)
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
cp ../.env.example .env
uvicorn server:app --host 0.0.0.0 --port 8001 --reload
```

### Frontend Setup (React + Tailwind CSS + Leaflet)
```bash
cd frontend
yarn install
yarn start
```

---

## 🛡 Strict Anti-Fake Government Data Protocol
NIRVANA never fabricates live sensors or government alerts. If official IMD or NDMA SACHET credentials are not provided in environment variables, the platform gracefully alerts the operator with exact missing configuration parameters and allows evaluation via the **Controlled Simulation Mode**.
