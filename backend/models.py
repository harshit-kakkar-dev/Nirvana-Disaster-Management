from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone
import uuid

class BaseDoc(BaseModel):
    model_config = ConfigDict(extra="ignore")

class UserRegister(BaseDoc):
    email: str
    password: str
    name: str
    role: str = "citizen" # "admin", "responder", "citizen"
    district: Optional[str] = "Ernakulam"
    unit_code: Optional[str] = None

class UserLogin(BaseDoc):
    email: str
    password: str

class UserResponse(BaseDoc):
    id: str
    email: str
    name: str
    role: str
    district: Optional[str] = "Ernakulam"
    unit_code: Optional[str] = None
    created_at: Optional[str] = None

class ZoneModel(BaseDoc):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    district: str
    name: str
    code: str
    population: int
    vulnerable_pop: int
    elevation_m: float
    flood_depth_m: float
    rainfall_mm: float
    time_to_impact_hrs: float
    road_density: float
    hazard_severity: float
    risk_score: float
    priority_tier: str  # "CRITICAL", "HIGH", "MEDIUM", "LOW"
    boundary_geojson: Dict[str, Any]
    center_coord: List[float]  # [lat, lng]
    assigned_shelter_id: Optional[str] = None
    evacuation_progress_pct: int = 0
    updated_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

class ShelterModel(BaseDoc):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    district: str
    name: str
    code: str
    coordinates: List[float] # [lat, lng]
    max_capacity: int
    current_occupancy: int
    available_capacity: int
    medical_support: bool = True
    accessibility_rating: float = 4.5
    food_water_days: int = 5
    power_backup: bool = True
    hazard_exposure_score: float = 10.0
    status: str = "OPEN" # "OPEN", "NEAR_CAPACITY", "FULL", "ISOLATED"
    updated_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

class RoadModel(BaseDoc):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    district: str
    name: str
    code: str
    coordinates_polyline: List[List[float]] # [[lat, lng], ...]
    road_type: str
    is_blocked: bool = False
    blockage_reason: Optional[str] = None
    water_depth_cm: float = 0.0
    passability_rating: float = 5.0 # 0.0 to 5.0

class RouteModel(BaseDoc):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    district: str
    zone_id: str
    shelter_id: str
    route_name: str
    polyline: List[List[float]]
    distance_km: float
    estimated_time_mins: int
    hazard_exposure_score: float
    road_risk_score: float
    blockage_penalty: float
    total_route_score: float
    is_recommended: bool
    why_selected: str
    is_blocked: bool = False

class ResponderUnitModel(BaseDoc):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    district: str
    unit_code: str
    team_lead: str
    contact: str
    current_location: List[float] # [lat, lng]
    assigned_zone_id: Optional[str] = None
    assigned_shelter_id: Optional[str] = None
    assigned_route_id: Optional[str] = None
    status: str = "AVAILABLE" # "AVAILABLE", "EN_ROUTE", "ON_SCENE", "EVACUATING", "COMPLETED"
    vehicle_type: str = "Amphibious Rescue Boat / NDRF Truck"
    personnel_count: int = 8
    last_updated: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

class GovernmentAlertModel(BaseDoc):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    source: str # "IMD", "NDMA_SACHET", "DATA_GOV_IN"
    external_id: str
    disaster_type: str
    severity: str # "Extreme", "Severe", "Moderate", "Advisory"
    headline: str
    description: str
    affected_area: str
    district: str
    issued_time: str
    expiry_time: str
    is_live: bool = False

class CitizenReportModel(BaseDoc):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    district: str
    zone_id: Optional[str] = None
    citizen_name: str
    phone: str
    coordinates: List[float]
    report_type: str # "SOS_RESCUE", "ROAD_BLOCKED", "SHELTER_FULL", "WATER_RISING"
    description: str
    people_count: int = 1
    status: str = "NEW" # "NEW", "ACKNOWLEDGED", "DISPATCHED", "RESOLVED"
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

class TimelineEventModel(BaseDoc):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    event_type: str
    description: str
    severity: str = "INFO" # "CRITICAL", "WARNING", "INFO", "SUCCESS"
    source: str = "NIRVANA Engine"
    district: str = "Ernakulam"

class RiskConfigModel(BaseDoc):
    w_hazard: float = 0.35
    w_exposure: float = 0.25
    w_vulnerability: float = 0.15
    w_impact_time: float = 0.15
    w_infra_risk: float = 0.10

class IncidentModel(BaseDoc):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    incident_code: str
    name: str
    disaster_type: str
    status: str = "ACTIVE"  # ACTIVE, MONITORING, RESOLVED, ARCHIVED
    severity: str = "Moderate"
    district: str
    affected_area: Optional[str] = None
    affected_zone_ids: List[str] = []
    source_alert_ids: List[str] = []
    start_time: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    last_updated: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    resolved_at: Optional[str] = None
    confidence: float = 1.0
    description: Optional[str] = None
