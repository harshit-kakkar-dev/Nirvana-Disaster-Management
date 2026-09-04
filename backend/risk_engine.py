from typing import Dict, Any, Tuple
from datetime import datetime, timezone

DEFAULT_WEIGHTS = {
    "hazard": 0.35,
    "exposure": 0.25,
    "vulnerability": 0.15,
    "impact_time": 0.15,
    "infra_risk": 0.10
}

def calculate_zone_risk(zone_data: Dict[str, Any], weights: Dict[str, float] = None) -> Tuple[float, str, Dict[str, float]]:
    w = weights or DEFAULT_WEIGHTS
    
    # 1. Hazard Severity Factor (0-100)
    # Combines rainfall (0-300mm), flood depth (0-4m), and base hazard severity
    rainfall_factor = min(100.0, (zone_data.get("rainfall_mm", 0.0) / 200.0) * 100.0)
    flood_factor = min(100.0, (zone_data.get("flood_depth_m", 0.0) / 3.0) * 100.0)
    base_hazard = float(zone_data.get("hazard_severity", 50.0))
    hazard_score = (0.4 * rainfall_factor) + (0.4 * flood_factor) + (0.2 * base_hazard)
    
    # 2. Population Exposure Factor (0-100)
    population = float(zone_data.get("population", 10000))
    vulnerable_pop = float(zone_data.get("vulnerable_pop", 2000))
    pop_density_factor = min(100.0, (population / 50000.0) * 100.0)
    vuln_ratio = min(100.0, (vulnerable_pop / max(1.0, population)) * 200.0)
    exposure_score = (0.6 * pop_density_factor) + (0.4 * vuln_ratio)
    
    # 3. Vulnerability Factor (0-100) - based on low elevation and terrain
    elevation = float(zone_data.get("elevation_m", 15.0))
    # Lower elevation = higher vulnerability
    elevation_vuln = max(0.0, min(100.0, (30.0 - elevation) / 30.0 * 100.0))
    vulnerability_score = elevation_vuln
    
    # 4. Time To Impact Factor (0-100)
    # Less hours to impact = higher urgency score
    impact_hrs = max(0.5, float(zone_data.get("time_to_impact_hrs", 6.0)))
    time_score = max(0.0, min(100.0, (12.0 - impact_hrs) / 12.0 * 100.0))
    
    # 5. Infrastructure / Road Density Risk (0-100)
    # Low road density = higher evacuation bottleneck
    road_density = float(zone_data.get("road_density", 5.0))
    infra_risk_score = max(0.0, min(100.0, (10.0 - road_density) * 10.0))
    
    # Total Weighted Risk
    raw_risk = (
        (w["hazard"] * hazard_score) +
        (w["exposure"] * exposure_score) +
        (w["vulnerability"] * vulnerability_score) +
        (w["impact_time"] * time_score) +
        (w["infra_risk"] * infra_risk_score)
    )
    risk_score = round(max(0.0, min(100.0, raw_risk)), 1)
    
    # Tier classification
    if risk_score >= 75.0:
        priority_tier = "CRITICAL — EVACUATE IMMEDIATELY"
    elif risk_score >= 50.0:
        priority_tier = "HIGH — EVACUATE SOON"
    elif risk_score >= 25.0:
        priority_tier = "MEDIUM — PREPARE / MONITOR"
    else:
        priority_tier = "LOW — MONITOR"
        
    breakdown = {
        "hazard_score": round(hazard_score, 1),
        "exposure_score": round(exposure_score, 1),
        "vulnerability_score": round(vulnerability_score, 1),
        "time_to_impact_score": round(time_score, 1),
        "infra_risk_score": round(infra_risk_score, 1),
        "formula": "Risk = (0.35×Hazard) + (0.25×Exposure) + (0.15×Vulnerability) + (0.15×TimeImpact) + (0.10×InfraRisk)"
    }
    
    return risk_score, priority_tier, breakdown
