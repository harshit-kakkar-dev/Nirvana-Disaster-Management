import React, { useState, useEffect } from "react";
import axios from "axios";
import { useDistrict } from "../context/DistrictContext";
import { 
  Radio, 
  MapPin, 
  ShieldAlert, 
  Navigation, 
  AlertTriangle, 
  CheckCircle2, 
  Send, 
  Clock, 
  Compass, 
  PhoneCall 
} from "lucide-react";

export default function FieldResponder() {
  const { district } = useDistrict();
  const [profile, setProfile] = useState(null);
  const [loading, setLoading] = useState(true);
  const [updating, setUpdating] = useState(false);
  const [hazardReport, setHazardReport] = useState("");
  const [reportSuccess, setReportSuccess] = useState(false);
  const [errorMsg, setErrorMsg] = useState(null);

  const backendUrl = process.env.REACT_APP_BACKEND_URL || "";

  const fetchProfile = async () => {
    try {
      const res = await axios.get(`${backendUrl}/api/responders/me`, { withCredentials: true });
      setProfile(res.data);
      setErrorMsg(null);
    } catch (e) {
      const detail = e.response?.data?.detail || e.message || "Unable to reach dispatch.";
      setErrorMsg(`Field dispatch link error: ${detail}`);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchProfile();
    const timer = setInterval(fetchProfile, 4000);
    return () => clearInterval(timer);
  }, [district]);

  const handleStatusChange = async (newStatus) => {
    if (!profile?.unit?.unit_code) return;
    setUpdating(true);
    setErrorMsg(null);
    try {
      await axios.put(`${backendUrl}/api/responders/${profile.unit.unit_code}/status`, {
        status: newStatus
      });
      await fetchProfile();
    } catch (e) {
      const detail = e.response?.data?.detail || e.message || "Status update failed.";
      setErrorMsg(`Could not update status: ${detail}`);
    } finally {
      setUpdating(false);
    }
  };

  const handleReportHazard = async (e) => {
    e.preventDefault();
    if (!hazardReport.trim() || !profile?.unit) return;
    try {
      await axios.post(`${backendUrl}/api/citizen/report-sos`, {
        citizen_name: `Field Unit ${profile.unit.unit_code} (${profile.unit.team_lead})`,
        phone: profile.unit.contact,
        coordinates: profile.unit.current_location,
        report_type: "ROAD_BLOCKED",
        description: `FIELD TELEMETRY: ${hazardReport}`,
        people_count: 0,
        district: district
      });
      setHazardReport("");
      setReportSuccess(true);
      setTimeout(() => setReportSuccess(false), 4000);
    } catch (e) {
      console.error(e);
    }
  };

  if (loading || !profile) {
    return (
      <div className="min-h-[calc(100vh-65px)] bg-[#090A0F] flex items-center justify-center text-[#94A3B8] font-mono">
        Connecting to field dispatch telemetry...
      </div>
    );
  }

  const { unit, zone, shelter, route_data } = profile;
  const statuses = ["AVAILABLE", "EN_ROUTE", "ON_SCENE", "EVACUATING", "COMPLETED"];

  return (
    <div className="min-h-[calc(100vh-65px)] bg-[#090A0F] text-white py-6 px-4 max-w-3xl mx-auto space-y-4">
      {errorMsg && (
        <div
          data-testid="responder-error-banner"
          className="p-3 rounded-lg bg-red-950/40 border border-red-500/50 text-red-300 text-xs font-mono flex items-start gap-2"
        >
          <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5" />
          <span>{errorMsg}</span>
        </div>
      )}
      {/* Unit Header Card */}
      <div className="p-4 rounded-xl bg-[#131622] border border-[#1E2438] flex flex-col sm:flex-row sm:items-center justify-between gap-3 shadow-xl">
        <div className="flex items-center gap-3">
          <div className="w-12 h-12 rounded-xl bg-purple-600/20 border border-purple-500/40 text-purple-400 flex items-center justify-center shrink-0">
            <Radio className="w-6 h-6 animate-pulse" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-lg font-black text-white">Unit {unit.unit_code}</h1>
              <span className="text-[10px] px-2 py-0.5 rounded bg-purple-500/20 text-purple-400 font-mono font-bold border border-purple-500/40">
                {unit.vehicle_type}
              </span>
            </div>
            <div className="text-xs text-[#94A3B8] font-mono">
              Team Lead: <strong className="text-white">{unit.team_lead}</strong> | District: <span className="text-cyan-400">{district}</span>
            </div>
          </div>
        </div>

        <div className="text-right font-mono text-xs">
          <div className="text-[#94A3B8]">Dispatch Status</div>
          <div className="font-bold text-yellow-400 text-sm">{unit.status}</div>
        </div>
      </div>

      {/* Mission Status Buttons */}
      <div className="p-4 rounded-xl bg-[#131622] border border-[#1E2438] space-y-2">
        <label className="text-xs font-mono text-[#94A3B8] uppercase tracking-wider block">
          Update Field Status:
        </label>
        <div className="grid grid-cols-2 sm:grid-cols-5 gap-2">
          {statuses.map((st) => (
            <button
              key={st}
              data-testid={`btn-responder-status-${st}`}
              disabled={updating}
              onClick={() => handleStatusChange(st)}
              className={`py-2 px-1 rounded-lg text-xs font-mono font-bold transition-all ${
                unit.status === st
                  ? "bg-purple-600 text-white shadow-[0_0_12px_rgba(147,51,234,0.5)] border border-purple-400"
                  : "bg-[#090A0F] text-[#94A3B8] hover:text-white border border-[#1E2438]"
              }`}
            >
              {st}
            </button>
          ))}
        </div>
      </div>

      {/* Assigned Mission Card */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* Evacuation Target Zone */}
        <div className="p-4 rounded-xl bg-[#131622] border border-[#1E2438] space-y-2">
          <div className="flex items-center justify-between text-xs">
            <span className="font-mono text-red-400 font-bold uppercase flex items-center gap-1.5">
              <ShieldAlert className="w-4 h-4" /> Assigned Evacuation Zone
            </span>
            <span className="px-1.5 py-0.5 rounded bg-red-500/20 text-red-400 font-mono text-[10px] font-bold">
              RISK {zone?.risk_score || "79.5"}
            </span>
          </div>
          <div className="font-black text-base text-white">{zone?.name || "Aluva Riverfront"}</div>
          <div className="text-xs text-[#94A3B8] space-y-1 font-mono">
            <div>Population: <strong className="text-white">{zone?.population?.toLocaleString()}</strong></div>
            <div>Flood Inundation: <strong className="text-red-400">{zone?.flood_depth_m}m depth</strong></div>
            <div>Priority: <strong className="text-white">{zone?.priority_tier}</strong></div>
          </div>
        </div>

        {/* Destination Shelter */}
        <div className="p-4 rounded-xl bg-[#131622] border border-[#1E2438] space-y-2">
          <div className="flex items-center justify-between text-xs">
            <span className="font-mono text-emerald-400 font-bold uppercase flex items-center gap-1.5">
              <CheckCircle2 className="w-4 h-4" /> Destination Shelter
            </span>
            <span className="px-1.5 py-0.5 rounded bg-emerald-500/20 text-emerald-400 font-mono text-[10px] font-bold">
              {shelter?.status || "OPEN"}
            </span>
          </div>
          <div className="font-black text-base text-white">{shelter?.name || "UC College Aluva"}</div>
          <div className="text-xs text-[#94A3B8] space-y-1 font-mono">
            <div>Capacity: <strong className="text-white">{shelter?.current_occupancy} / {shelter?.max_capacity}</strong></div>
            <div>Available Space: <strong className="text-emerald-400">{shelter?.available_capacity} Evacuees</strong></div>
            <div>Medical Aid: <strong className="text-white">{shelter?.medical_support ? "Full Trauma Team" : "Basic"}</strong></div>
          </div>
        </div>
      </div>

      {/* Hazard-Filtered Safe Route Card */}
      {route_data?.recommended && (
        <div className="p-4 rounded-xl bg-[#131622] border border-cyan-500/40 space-y-3 shadow-xl">
          <div className="flex items-center justify-between">
            <span className="text-xs font-mono font-bold text-cyan-400 uppercase flex items-center gap-1.5">
              <Navigation className="w-4 h-4" /> Recommended Safe Dispatch Corridor
            </span>
            <span className="text-xs font-mono text-white">
              {route_data.recommended.distance_km} km ({route_data.recommended.estimated_time_mins} mins)
            </span>
          </div>

          <div className="p-3 rounded-lg bg-[#090A0F] border border-[#1E2438] space-y-1.5">
            <div className="font-bold text-sm text-white font-sans">
              {route_data.recommended.route_name}
            </div>
            <div className="text-xs text-emerald-400 font-sans">
              ✔ {route_data.recommended.why_selected}
            </div>
          </div>
        </div>
      )}

      {/* Field Telemetry Hazard Report */}
      <form onSubmit={handleReportHazard} className="p-4 rounded-xl bg-[#131622] border border-[#1E2438] space-y-3">
        <label className="text-xs font-mono text-amber-400 font-bold uppercase flex items-center gap-1.5">
          <AlertTriangle className="w-4 h-4" /> Report On-Ground Road Blockage / Submergence
        </label>
        <textarea
          rows={2}
          value={hazardReport}
          onChange={(e) => setHazardReport(e.target.value)}
          placeholder="e.g. Marthanda Varma lower ramp water level crossed 80cm. Bridge approach impassable for standard vehicles."
          className="w-full p-2.5 rounded-lg bg-[#090A0F] border border-[#1E2438] text-white text-xs outline-none focus:border-purple-500 transition-colors font-sans"
        />
        {reportSuccess && (
          <div className="text-xs font-mono text-emerald-400">
            ✔ Incident logged. Control room timeline updated.
          </div>
        )}
        <button
          type="submit"
          data-testid="btn-responder-report-hazard"
          className="px-4 py-2 rounded-lg bg-purple-600 hover:bg-purple-700 text-white font-bold text-xs font-mono transition-all flex items-center gap-1.5"
        >
          <Send className="w-3.5 h-3.5" /> Send Field Telemetry
        </button>
      </form>
    </div>
  );
}
