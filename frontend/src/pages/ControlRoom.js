import React, { useState, useEffect } from "react";
import axios from "axios";
import { useDistrict } from "../context/DistrictContext";
import InteractiveGisMap from "../components/InteractiveGisMap";
import { 
  ShieldAlert, 
  Activity, 
  AlertTriangle, 
  Home, 
  Route, 
  Radio, 
  Clock, 
  CheckCircle2, 
  Zap, 
  CloudRain, 
  Waves, 
  Sliders, 
  ChevronRight,
  Maximize2
} from "lucide-react";

export default function ControlRoom() {
  const { district, simulationState, escalateDisaster, resetSimulation, isEscalating, lastError, setLastError, districts } = useDistrict();
  const [zones, setZones] = useState([]);
  const [shelters, setShelters] = useState([]);
  const [roads, setRoads] = useState([]);
  const [responders, setResponders] = useState([]);
  const [alerts, setAlerts] = useState([]);
  const [timeline, setTimeline] = useState([]);
  const [incidents, setIncidents] = useState([]);
  const [selectedZone, setSelectedZone] = useState(null);
  const [activeRoute, setActiveRoute] = useState(null);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState(null);
  const [activeTab, setActiveTab] = useState("zones"); // "zones", "shelters", "roads", "timeline"

  const backendUrl = process.env.REACT_APP_BACKEND_URL || "";

  const loadData = async () => {
    try {
      const [zRes, sRes, rRes, resRes, aRes, tRes, iRes] = await Promise.all([
        axios.get(`${backendUrl}/api/zones?district=${district}`),
        axios.get(`${backendUrl}/api/shelters?district=${district}`),
        axios.get(`${backendUrl}/api/roads?district=${district}`),
        axios.get(`${backendUrl}/api/responders?district=${district}`),
        axios.get(`${backendUrl}/api/alerts?district=${district}`),
        axios.get(`${backendUrl}/api/timeline?district=${district}`),
        axios.get(`${backendUrl}/api/incidents?district=${district}`)
      ]);

      setZones(zRes.data);
      setShelters(sRes.data);
      setRoads(rRes.data);
      setResponders(resRes.data);
      setAlerts(aRes.data);
      setTimeline(tRes.data);
      setIncidents(iRes.data);
      setLoadError(null);

      if (zRes.data.length > 0 && (!selectedZone || !zRes.data.find(z => z.id === selectedZone.id))) {
        setSelectedZone(zRes.data[0]);
      }
    } catch (e) {
      const detail = e.response?.data?.detail || e.message || "Unknown error";
      setLoadError(`Command feed disrupted: ${detail}`);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    setSelectedZone(null); // reset when district changes
    setActiveRoute(null);
    loadData();
    const interval = setInterval(loadData, 4000);
    return () => clearInterval(interval);
  }, [district]);

  // Calculate route when selectedZone changes
  useEffect(() => {
    if (selectedZone) {
      calculateRouteForZone(selectedZone);
    }
  }, [selectedZone, roads, shelters]);

  const calculateRouteForZone = async (zone) => {
    try {
      const res = await axios.post(`${backendUrl}/api/routes/calculate`, {
        zone_id: zone.id,
        district: district
      });
      setActiveRoute(res.data.routes);
    } catch (e) {
      console.error(e);
    }
  };

  const handleToggleRoad = async (road) => {
    try {
      await axios.put(`${backendUrl}/api/roads/${road.id}/toggle-block`, {
        is_blocked: !road.is_blocked,
        blockage_reason: road.is_blocked ? null : "Flood inundation breach",
        water_depth_cm: road.is_blocked ? 0.0 : 75.0
      });
      await loadData();
    } catch (e) {
      console.error(e);
    }
  };

  const districtMeta = districts?.find((d) => d.id === district);
  const mapCenter = districtMeta?.center || (district === "Cuttack" ? [20.47, 85.89] : district === "Koshi_Basin" ? [27.55, 86.20] : [10.08, 76.33]);
  const mapZoom = districtMeta?.zoom || (district === "Koshi_Basin" ? 9 : 12);
  const activeRoutesList = activeRoute ? [activeRoute.recommended, activeRoute.alternative].filter(Boolean) : [];
  const getAffectedZones = (incident) => {
    const affectedIds = incident.affected_zone_ids || [];

    return zones
      .filter((zone) => affectedIds.includes(zone.id))
      .sort((a, b) => (b.risk_score || 0) - (a.risk_score || 0));
  };
  const getAssignedShelter = (zone) => {
    if (!zone?.assigned_shelter_id) return null;
  
    return shelters.find(
      (shelter) => shelter.id === zone.assigned_shelter_id
    ) || null;
  };

  return (
    <div className="min-h-[calc(100vh-65px)] bg-[#090A0F] text-white p-3 sm:p-5 space-y-4">
      {/* Top Banner: Dynamic Replanning & Official Feed Status */}
      <div className="p-3.5 rounded-xl bg-[#131622] border border-[#1E2438] flex flex-col lg:flex-row items-center justify-between gap-4 shadow-xl">
        <div className="flex items-center gap-3 w-full lg:w-auto">
          <div className="w-10 h-10 rounded-lg bg-[#FF3B30] flex items-center justify-center text-white font-black shadow-[0_0_15px_rgba(255,59,48,0.5)] shrink-0">
            <ShieldAlert className="w-5 h-5" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-base font-black tracking-wide text-white uppercase">
                SDMA Emergency Command & Decision Room
              </h1>
              <span className="text-[10px] px-2 py-0.5 rounded bg-[#1E2438] font-mono text-cyan-400 border border-[#2E3650]">
                {district} Basin
              </span>
            </div>
            <p className="text-xs text-[#94A3B8]">
              Automated continuous replanning loop active. Official weather observations streamed from IMD Doppler radar.
            </p>
          </div>
        </div>

        {/* Action Controls */}
        <div className="flex items-center gap-2 w-full lg:w-auto justify-end">
          {simulationState.is_active ? (
            <button
              data-testid="btn-reset-simulation"
              onClick={resetSimulation}
              disabled={isEscalating}
              className="px-4 py-2 rounded-lg bg-[#1E2438] hover:bg-[#2E3650] text-white text-xs font-bold font-mono transition-all border border-[#2E3650]"
            >
              {isEscalating ? "Resetting..." : "🔄 Reset to Baseline"}
            </button>
          ) : (
            <button
              data-testid="btn-simulate-escalation"
              onClick={escalateDisaster}
              disabled={isEscalating}
              className="px-4 py-2 rounded-lg bg-[#FF3B30] hover:bg-[#FF3B30]/90 text-white text-xs font-bold font-mono transition-all shadow-[0_0_20px_rgba(255,59,48,0.5)] flex items-center gap-2"
            >
              <Zap className="w-4 h-4 animate-bounce" />
              {isEscalating ? "Simulating Escalation..." : "⚡ SIMULATE DISASTER ESCALATION"}
            </button>
          )}
        </div>
      </div>

      {/* Error banner: shown when either data fetch or escalation fails */}
      {(loadError || lastError) && (
        <div
          data-testid="control-room-error-banner"
          className="p-3 rounded-lg bg-red-950/50 border border-red-500/50 flex items-start gap-3 text-xs"
        >
          <AlertTriangle className="w-4 h-4 text-red-400 shrink-0 mt-0.5" />
          <div className="flex-1 space-y-1">
            <div className="font-bold text-red-300 font-mono uppercase tracking-wider">
              Command Feed Fault
            </div>
            <div className="text-red-200">{loadError || lastError}</div>
          </div>
          <button
            onClick={() => { setLoadError(null); setLastError && setLastError(null); }}
            className="text-red-300 hover:text-white font-mono text-xs shrink-0"
          >
            Dismiss
          </button>
        </div>
      )}

      {/* Official Government Warning Ticker */}
      {alerts.length > 0 && (
        <div className="p-2.5 rounded-lg bg-red-950/40 border border-red-500/40 flex items-center gap-3 text-xs">
          <AlertTriangle className="w-4 h-4 text-red-400 shrink-0 animate-pulse" />
          <div className="flex-1 overflow-hidden">
            <div className="font-bold text-red-300 font-mono inline-block mr-2">
              [{alerts[0].source} {alerts[0].severity} ALERT]:
            </div>
            <span className="text-white">{alerts[0].headline}</span>
            <span className="text-[#94A3B8] ml-2 italic">Issued: {alerts[0].issued_time}</span>
          </div>
        </div>
      )}
      {/* Active Incident Command State */}
      <div className="p-3.5 rounded-xl bg-[#131622] border border-[#1E2438] shadow-xl">
        <div className="flex items-center justify-between mb-3">
          <div className="flex items-center gap-2">
            <Activity className="w-4 h-4 text-cyan-400" />
            <span className="font-bold text-xs uppercase tracking-wider text-white">
              Active Incident State
            </span>
          </div>
      
          <span className="text-[10px] font-mono text-[#94A3B8]">
            {incidents.length} incident{incidents.length === 1 ? "" : "s"}
          </span>
        </div>
      
        {incidents.length > 0 ? (
          <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-2">
            {incidents
              .filter((incident) =>
                ["ACTIVE", "MONITORING"].includes(
                  String(incident.status || "").toUpperCase()
                )
              )
              .map((incident) => {
                const status = String(incident.status || "ACTIVE").toUpperCase();
      
                const statusClass =
                  status === "ACTIVE"
                    ? "bg-red-500/15 text-red-400 border-red-500/30"
                    : "bg-amber-500/15 text-amber-400 border-amber-500/30";
      
                return (
                  <div
                    key={incident.id}
                    className="p-3 rounded-lg bg-[#090A0F] border border-[#1E2438]"
                  >
                    <div className="flex items-start justify-between gap-2">
                      <div>
                        <div className="font-bold text-sm text-white">
                          {incident.name}
                        </div>
      
                        <div className="text-[10px] text-[#64748B] font-mono mt-0.5">
                          {incident.incident_code || incident.id}
                        </div>
                      </div>
      
                      <span
                        className={`px-2 py-0.5 rounded border text-[9px] font-bold font-mono ${statusClass}`}
                      >
                        {status}
                      </span>
                    </div>
      
                    <div className="grid grid-cols-2 gap-2 mt-3 text-[10px] font-mono">
                      <div>
                        <div className="text-[#64748B]">TYPE</div>
                        <div className="text-white">
                          {incident.disaster_type || "UNKNOWN"}
                        </div>
                      </div>
      
                      <div>
                        <div className="text-[#64748B]">SEVERITY</div>
                        <div className="text-orange-400">
                          {incident.severity || "MODERATE"}
                        </div>
                      </div>
      
                      <div>
                        <div className="text-[#64748B]">AFFECTED ZONES</div>
                        <div className="text-cyan-400">
                          {incident.affected_zone_ids?.length || 0}
                        </div>
                      </div>
      
                      <div>
                        <div className="text-[#64748B]">LAST UPDATED</div>
                        <div className="text-white">
                          {incident.last_updated
                            ? new Date(incident.last_updated).toLocaleTimeString()
                            : "—"}
                        </div>
                      </div>
                    </div>
      
                    {incident.description && (
                      <div className="mt-2 pt-2 border-t border-[#1E2438] text-[10px] text-[#94A3B8]">
                        {incident.description}
                      </div>
                    )}
                    
                    {/* Incident → Affected Zones → Risk */}
                    {getAffectedZones(incident).length > 0 && (
                      <div className="mt-3 pt-3 border-t border-[#1E2438]">
                        <div className="text-[9px] font-bold uppercase tracking-wider text-[#64748B] mb-2">
                          Affected Zones & Current Risk
                        </div>
                    
                        <div className="space-y-1.5">
                          {getAffectedZones(incident).map((zone) => {
                            const isCritical = zone.priority_tier?.includes("CRITICAL");
                            const isHigh = zone.priority_tier?.includes("HIGH");
                            const assignedShelter = getAssignedShelter(zone);
                            const getAssignedShelter = (zone) => {
                              if (!zone?.assigned_shelter_id) return null;
                            
                              return shelters.find(
                                (shelter) => shelter.id === zone.assigned_shelter_id
                              ) || null;
                            };
                    
                            return (
                              <div
                                key={zone.id}
                                onClick={() => setSelectedZone(zone)}
                                className="px-2 py-2 rounded bg-[#131622] border border-[#1E2438] hover:border-cyan-500/40 cursor-pointer"
                              >
                                <div className="flex items-center justify-between gap-2">
                                  <div className="flex items-center gap-2 min-w-0">
                                    <span
                                      className={`w-2 h-2 rounded-full shrink-0 ${
                                        isCritical
                                          ? "bg-red-500"
                                          : isHigh
                                          ? "bg-orange-500"
                                          : "bg-yellow-400"
                                      }`}
                                    />
                              
                                    <span className="text-[10px] text-white truncate">
                                      {zone.name}
                                    </span>
                                  </div>
                    
                                <div className="flex items-center gap-2 shrink-0">
                                  <span className="text-[9px] font-mono text-[#64748B]">
                                    {zone.priority_tier?.split("—")[0]?.trim()}
                                  </span>
                    
                                  <span
                                    className={`px-1.5 py-0.5 rounded text-[10px] font-mono font-bold ${
                                      isCritical
                                        ? "bg-red-500/20 text-red-400"
                                        : isHigh
                                        ? "bg-orange-500/20 text-orange-400"
                                        : "bg-yellow-500/20 text-yellow-400"
                                    }`}
                                  >
                                    {zone.risk_score}
                                  </span>
                                </div>
                              </div>
                            );
                          })}
                        </div>
                      </div>
                    )}
                  </div>
                );
              })}
      
            {incidents.filter((incident) =>
              ["ACTIVE", "MONITORING"].includes(
                String(incident.status || "").toUpperCase()
              )
            ).length === 0 && (
              <div className="md:col-span-2 xl:col-span-3 py-4 text-center text-xs text-[#64748B] font-mono">
                No active or monitoring incidents in this district.
              </div>
            )}
          </div>
        ) : (
          <div className="py-4 text-center text-xs text-[#64748B] font-mono">
            No incidents reported for this district.
          </div>
        )}
      </div>
      {/* Main HUD Layout */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
        {/* Left Column: Zone Risk Ranking & Shelter Overview (4 Cols) */}
        <div className="lg:col-span-4 space-y-4">
          {/* Tabs Selector */}
          <div className="flex rounded-lg bg-[#131622] p-1 border border-[#1E2438]">
            <button
              data-testid="tab-zones"
              onClick={() => setActiveTab("zones")}
              className={`flex-1 py-1.5 rounded text-xs font-bold transition-all ${
                activeTab === "zones" ? "bg-[#1E2438] text-white shadow" : "text-[#94A3B8] hover:text-white"
              }`}
            >
              Risk Zones ({zones.length})
            </button>
            <button
              data-testid="tab-shelters"
              onClick={() => setActiveTab("shelters")}
              className={`flex-1 py-1.5 rounded text-xs font-bold transition-all ${
                activeTab === "shelters" ? "bg-[#1E2438] text-white shadow" : "text-[#94A3B8] hover:text-white"
              }`}
            >
              Shelters ({shelters.length})
            </button>
            <button
              data-testid="tab-roads"
              onClick={() => setActiveTab("roads")}
              className={`flex-1 py-1.5 rounded text-xs font-bold transition-all ${
                activeTab === "roads" ? "bg-[#1E2438] text-white shadow" : "text-[#94A3B8] hover:text-white"
              }`}
            >
              Roads ({roads.length})
            </button>
          </div>

          {/* Tab 1: Zone Prioritization List */}
          {activeTab === "zones" && (
            <div className="p-3.5 rounded-xl bg-[#131622] border border-[#1E2438] space-y-3">
              <div className="flex items-center justify-between">
                <span className="font-bold text-xs uppercase tracking-wider text-white">
                  Dynamic Risk Prioritization
                </span>
                <span className="text-[10px] font-mono text-[#0EA5E9]">
                  Sorted: Highest Urgency
                </span>
              </div>

              <div className="space-y-2 max-h-[420px] overflow-y-auto pr-1">
                {zones.map((zone) => {
                  const isSelected = selectedZone?.id === zone.id;
                  const isCritical = zone.priority_tier?.includes("CRITICAL");
                  const isHigh = zone.priority_tier?.includes("HIGH");

                  return (
                    <div
                      key={zone.id}
                      data-testid={`zone-card-${zone.id}`}
                      onClick={() => setSelectedZone(zone)}
                      className={`p-3 rounded-lg border transition-all cursor-pointer ${
                        isSelected
                          ? "bg-[#1A2238] border-cyan-500 shadow-[0_0_12px_rgba(6,182,212,0.3)]"
                          : "bg-[#090A0F] border-[#1E2438] hover:border-[#2E3650]"
                      }`}
                    >
                      <div className="flex items-start justify-between gap-2">
                        <div>
                          <div className="font-bold text-xs text-white flex items-center gap-1.5">
                            {zone.name}
                            {isCritical && (
                              <span className="w-2 h-2 rounded-full bg-red-500 animate-ping" />
                            )}
                          </div>
                          <div className="text-[11px] font-mono text-[#94A3B8]">
                            Pop: {zone.population?.toLocaleString()} | Water: {zone.flood_depth_m}m | Rain: {zone.rainfall_mm}mm
                          </div>
                        </div>

                        <div className="text-right shrink-0">
                          <span
                            className={`px-2 py-0.5 rounded font-mono font-bold text-xs ${
                              isCritical
                                ? "bg-red-500/20 text-red-400 border border-red-500/40"
                                : isHigh
                                ? "bg-orange-500/20 text-orange-400 border border-orange-500/40"
                                : "bg-yellow-500/20 text-yellow-400 border border-yellow-500/40"
                            }`}
                          >
                            {zone.risk_score}
                          </span>
                          <div className="text-[9px] font-mono text-[#64748B] mt-0.5">
                            {zone.priority_tier?.split("—")[0]}
                          </div>
                        </div>
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          )}

          {/* Tab 2: Shelters */}
          {activeTab === "shelters" && (
            <div className="p-3.5 rounded-xl bg-[#131622] border border-[#1E2438] space-y-3">
              <div className="flex items-center justify-between">
                <span className="font-bold text-xs uppercase tracking-wider text-white">
                  Shelter Capacity & Medical Aid
                </span>
              </div>
              <div className="space-y-2 max-h-[420px] overflow-y-auto pr-1">
                {shelters.map((s) => {
                  const pct = Math.round((s.current_occupancy / s.max_capacity) * 100);
                  const isFull = pct >= 95;
                  return (
                    <div key={s.id} className="p-3 rounded-lg bg-[#090A0F] border border-[#1E2438] space-y-2">
                      <div className="flex items-start justify-between">
                        <div className="font-bold text-xs text-white">{s.name}</div>
                        <span className={`text-[10px] font-mono px-1.5 py-0.5 rounded font-bold ${
                          isFull ? "bg-red-500/20 text-red-400" : "bg-green-500/20 text-green-400"
                        }`}>
                          {pct}% FULL
                        </span>
                      </div>
                      {/* Progress bar */}
                      <div className="w-full bg-[#1E2438] rounded-full h-1.5 overflow-hidden">
                        <div
                          className={`h-full ${isFull ? "bg-red-500" : "bg-emerald-500"}`}
                          style={{ width: `${pct}%` }}
                        />
                      </div>
                      <div className="flex justify-between text-[11px] font-mono text-[#94A3B8]">
                        <span>Available: <strong className="text-white">{s.available_capacity}</strong></span>
                        <span>Ration: <strong className="text-white">{s.food_water_days}d</strong></span>
                        <span>Medical: <strong className="text-cyan-400">{s.medical_support ? "Yes" : "Basic"}</strong></span>
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          )}

          {/* Tab 3: Roads */}
          {activeTab === "roads" && (
            <div className="p-3.5 rounded-xl bg-[#131622] border border-[#1E2438] space-y-3">
              <div className="flex items-center justify-between">
                <span className="font-bold text-xs uppercase tracking-wider text-white">
                  Road Network & Flood Submergence
                </span>
                <span className="text-[10px] font-mono text-[#94A3B8]">Click to toggle blockage</span>
              </div>
              <div className="space-y-2 max-h-[420px] overflow-y-auto pr-1">
                {roads.map((r) => (
                  <div key={r.id} className="p-3 rounded-lg bg-[#090A0F] border border-[#1E2438] flex items-center justify-between gap-2">
                    <div>
                      <div className="font-bold text-xs text-white">{r.name}</div>
                      <div className="text-[11px] font-mono text-[#94A3B8]">
                        Type: {r.road_type} {r.is_blocked && `| Submerged ${r.water_depth_cm}cm`}
                      </div>
                    </div>
                    <button
                      data-testid={`btn-toggle-road-${r.id}`}
                      onClick={() => handleToggleRoad(r)}
                      className={`px-2.5 py-1 rounded text-xs font-mono font-bold transition-all ${
                        r.is_blocked
                          ? "bg-red-500/20 text-red-400 border border-red-500/40 hover:bg-red-500/30"
                          : "bg-green-500/20 text-green-400 border border-green-500/40 hover:bg-green-500/30"
                      }`}
                    >
                      {r.is_blocked ? "BLOCKED" : "OPEN"}
                    </button>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Dynamic Risk Formula Explanation Card */}
          <div className="p-3.5 rounded-xl bg-[#131622] border border-[#1E2438] text-xs space-y-1.5 font-mono">
            <div className="font-bold text-white uppercase text-[11px] flex items-center gap-1.5">
              <Sliders className="w-3.5 h-3.5 text-[#0EA5E9]" />
              Transparent Dynamic Risk Model
            </div>
            <div className="p-2 rounded bg-[#090A0F] border border-[#1E2438] text-[10px] text-cyan-300">
              Risk = 0.35(Hazard) + 0.25(Exposure) + 0.15(Vuln) + 0.15(TimeImpact) + 0.10(InfraRisk)
            </div>
            <div className="text-[10px] text-[#94A3B8]">
              Automated recalculation occurs whenever rainfall, flood levels, or bridge closures update.
            </div>
          </div>
        </div>

        {/* Center/Right: Interactive GIS Map & Dynamic Route Panel (8 Cols) */}
        <div className="lg:col-span-8 space-y-4">
          {/* Interactive Leaflet GIS Map */}
          <div className="p-3.5 rounded-xl bg-[#131622] border border-[#1E2438] shadow-2xl space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[#1E2438] pb-2">
              <div className="flex items-center gap-2 font-bold text-sm text-white">
                <Maximize2 className="w-4 h-4 text-[#0EA5E9]" />
                Live GIS Operational Map — {district} Basin
              </div>
              {/* Legend */}
              <div className="flex flex-wrap items-center gap-3 text-[11px] font-mono">
                <span className="flex items-center gap-1 text-red-400"><span className="w-2.5 h-2.5 rounded-full bg-[#FF3B30]" /> Critical</span>
                <span className="flex items-center gap-1 text-orange-400"><span className="w-2.5 h-2.5 rounded-full bg-[#F97316]" /> High</span>
                <span className="flex items-center gap-1 text-yellow-400"><span className="w-2.5 h-2.5 rounded-full bg-[#FACC15]" /> Medium</span>
                <span className="flex items-center gap-1 text-emerald-400"><span className="w-2.5 h-2.5 rounded-full bg-[#10B981]" /> Safe Shelter</span>
                <span className="flex items-center gap-1 text-purple-400"><span className="w-2.5 h-2.5 rounded-full bg-[#8B5CF6]" /> NDRF Unit</span>
              </div>
            </div>

            <InteractiveGisMap
              center={mapCenter}
              zoom={mapZoom}
              zones={zones}
              shelters={shelters}
              roads={roads}
              routes={activeRoutesList}
              responders={responders}
              selectedZone={selectedZone}
              onSelectZone={(z) => setSelectedZone(z)}
              className="h-[460px] w-full rounded-lg overflow-hidden border border-[#1E2438]"
            />
          </div>

          {/* Safe Route & Incident Timeline Split */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {/* Safe Route Inspector */}
            <div className="p-3.5 rounded-xl bg-[#131622] border border-[#1E2438] space-y-3">
              <div className="flex items-center justify-between">
                <span className="font-bold text-xs uppercase text-white flex items-center gap-1.5">
                  <Route className="w-3.5 h-3.5 text-cyan-400" />
                  Hazard-Aware Safe Route
                </span>
                <span className="text-[10px] font-mono text-cyan-400">
                  {selectedZone?.name || "Select Zone"}
                </span>
              </div>

              {activeRoute?.recommended ? (
                <div className="space-y-2 text-xs font-mono">
                  <div className="p-2.5 rounded bg-[#090A0F] border border-cyan-500/40 space-y-1">
                    <div className="font-bold text-cyan-300 font-sans text-sm">
                      {activeRoute.recommended.route_name}
                    </div>
                    <div className="text-[#94A3B8]">
                      Distance: <strong className="text-white">{activeRoute.recommended.distance_km} km</strong> | Est. Time: <strong className="text-white">{activeRoute.recommended.estimated_time_mins} mins</strong>
                    </div>
                    <div className="text-emerald-400 text-[11px] font-sans pt-1 border-t border-[#1E2438]">
                      ✔ {activeRoute.recommended.why_selected}
                    </div>
                  </div>

                  {activeRoute.alternative && (
                    <div className="p-2 rounded bg-[#090A0F]/60 border border-[#1E2438] text-[11px] text-[#64748B]">
                      <div className="font-bold text-[#94A3B8]">{activeRoute.alternative.route_name}</div>
                      <div>{activeRoute.alternative.why_selected}</div>
                    </div>
                  )}
                </div>
              ) : (
                <div className="text-xs text-[#94A3B8] font-mono py-4 text-center">
                  Select an evacuation zone on the map to compute optimal safe corridors.
                </div>
              )}
            </div>

            {/* Incident Timeline */}
            <div className="p-3.5 rounded-xl bg-[#131622] border border-[#1E2438] space-y-3">
              <div className="flex items-center justify-between">
                <span className="font-bold text-xs uppercase text-white flex items-center gap-1.5">
                  <Clock className="w-3.5 h-3.5 text-amber-400" />
                  Live Incident Timeline
                </span>
                <span className="text-[10px] font-mono text-[#94A3B8]">
                  Chronological
                </span>
              </div>

              <div className="space-y-2 max-h-[160px] overflow-y-auto pr-1 text-xs">
                {timeline.map((event) => (
                  <div key={event.id} className="p-2 rounded bg-[#090A0F] border border-[#1E2438] space-y-0.5">
                    <div className="flex items-center justify-between font-mono text-[10px]">
                      <span className="text-amber-400 font-bold">{event.timestamp}</span>
                      <span className="text-[#64748B]">{event.source}</span>
                    </div>
                    <div className="text-white font-sans text-[11px]">{event.description}</div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
