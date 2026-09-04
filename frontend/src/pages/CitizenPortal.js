import React, { useState, useEffect } from "react";
import axios from "axios";
import { useDistrict } from "../context/DistrictContext";
import { MapContainer, TileLayer, Marker, Polyline, Popup, Circle } from "react-leaflet";
import L from "leaflet";
import { 
  ShieldAlert, 
  MapPin, 
  Home, 
  Navigation, 
  AlertTriangle, 
  PhoneCall, 
  LifeBuoy, 
  Send, 
  Compass, 
  CheckCircle2, 
  Users 
} from "lucide-react";

const citizenIcon = L.divIcon({
  className: "citizen-loc-marker",
  html: `<div style="width:20px;height:20px;border-radius:50%;background:#0EA5E9;border:3px solid #fff;box-shadow:0 0 12px rgba(14,165,233,0.8);"></div>`,
  iconSize: [20, 20], iconAnchor: [10, 10],
});
const shelterIcon = L.divIcon({
  className: "shelter-marker",
  html: `<div style="width:26px;height:26px;border-radius:6px;background:#10B981;color:#fff;display:flex;align-items:center;justify-content:center;font-weight:bold;font-family:monospace;font-size:10px;border:2px solid #fff;box-shadow:0 4px 10px rgba(0,0,0,0.5);">SH</div>`,
  iconSize: [26, 26], iconAnchor: [13, 13],
});

export default function CitizenPortal() {
  const { district } = useDistrict();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [errorMsg, setErrorMsg] = useState(null);
  const [selectedZoneId, setSelectedZoneId] = useState("");
  const [gpsDetecting, setGpsDetecting] = useState(false);
  const [gpsCoords, setGpsCoords] = useState(null); // [lat, lng]
  const [gpsAccuracy, setGpsAccuracy] = useState(null);
  const [sosModal, setSosModal] = useState(false);
  const [sosForm, setSosForm] = useState({ name: "", phone: "", description: "", people: 1, type: "SOS_RESCUE" });
  const [sosSent, setSosSent] = useState(false);

  const backendUrl = process.env.REACT_APP_BACKEND_URL || "";

  const fetchCitizenStatus = async (zoneId = selectedZoneId, lat = null, lng = null) => {
    try {
      let url = `${backendUrl}/api/citizen/status?district=${district}`;
      if (zoneId) url += `&zone_id=${zoneId}`;
      if (lat && lng) url += `&lat=${lat}&lng=${lng}`;
      const res = await axios.get(url);
      setData(res.data);
      setErrorMsg(null);
      if (res.data.zone && !selectedZoneId) {
        setSelectedZoneId(res.data.zone.id);
      }
    } catch (e) {
      const detail = e.response?.data?.detail || e.message || "Broadcast link down.";
      setErrorMsg(`Unable to fetch safety broadcast: ${detail}`);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    setSelectedZoneId("");
    fetchCitizenStatus("", null, null);
  }, [district]);

  useEffect(() => {
    const timer = setInterval(() => {
      if (gpsCoords) {
        fetchCitizenStatus("", gpsCoords[0], gpsCoords[1]);
      } else {
        fetchCitizenStatus(selectedZoneId);
      }
    }, 6000);
    return () => clearInterval(timer);
  }, [selectedZoneId, gpsCoords, district]);

  const handleZoneChange = (zId) => {
    setSelectedZoneId(zId);
    setGpsCoords(null);
    fetchCitizenStatus(zId);
  };

  const handleGpsDetect = () => {
    setGpsDetecting(true);
    setErrorMsg(null);
    if (!navigator.geolocation) {
      setGpsDetecting(false);
      setErrorMsg("Geolocation is not supported by this browser.");
      return;
    }
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        setGpsDetecting(false);
        const lat = pos.coords.latitude;
        const lng = pos.coords.longitude;
        setGpsCoords([lat, lng]);
        setGpsAccuracy(Math.round(pos.coords.accuracy));
        fetchCitizenStatus("", lat, lng);
      },
      (err) => {
        setGpsDetecting(false);
        const reasons = {
          1: "Location permission denied. Enable location access in your browser settings.",
          2: "Location unavailable. Try again outdoors with GPS signal.",
          3: "Location request timed out. Try again.",
        };
        setErrorMsg(reasons[err.code] || `GPS error: ${err.message}`);
      },
      { enableHighAccuracy: true, timeout: 15000, maximumAge: 30000 }
    );
  };

  const handleSosSubmit = async (e) => {
    e.preventDefault();
    try {
      await axios.post(`${backendUrl}/api/citizen/report-sos`, {
        citizen_name: sosForm.name,
        phone: sosForm.phone,
        coordinates: data?.zone?.center_coord || [10.10, 76.35],
        report_type: sosForm.type,
        description: sosForm.description,
        people_count: Number(sosForm.people),
        district: district
      });
      setSosSent(true);
      setTimeout(() => {
        setSosSent(false);
        setSosModal(false);
        setSosForm({ name: "", phone: "", description: "", people: 1, type: "SOS_RESCUE" });
      }, 3000);
    } catch (e) {
      console.error(e);
    }
  };

  if (loading || !data) {
    return (
      <div className="min-h-[calc(100vh-65px)] bg-[#090A0F] flex items-center justify-center text-[#94A3B8] font-mono">
        Connecting to district safety broadcast...
      </div>
    );
  }

  const { zone, shelter, route, alerts, all_zones } = data;
  const isCritical = zone?.priority_tier?.includes("CRITICAL");
  const isHigh = zone?.priority_tier?.includes("HIGH");

  return (
    <div className="min-h-[calc(100vh-65px)] bg-[#090A0F] text-white py-6 px-4 max-w-2xl mx-auto space-y-4">
      {/* Location Selector (GPS + Manual Fallback as requested) */}
      <div className="p-4 rounded-xl bg-[#131622] border border-[#1E2438] space-y-3 shadow-xl">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
          <label className="text-xs font-mono text-[#94A3B8] flex items-center gap-1.5 uppercase font-bold">
            <MapPin className="w-3.5 h-3.5 text-[#0EA5E9]" />
            Your Location / Pincode Zone
          </label>
          <button
            data-testid="btn-citizen-gps-detect"
            onClick={handleGpsDetect}
            disabled={gpsDetecting}
            className="px-3 py-1 rounded bg-[#1E2438] hover:bg-[#2E3650] text-[#0EA5E9] text-xs font-mono font-bold flex items-center gap-1.5 border border-[#2E3650] self-start sm:self-auto"
          >
            <Compass className={`w-3.5 h-3.5 ${gpsDetecting ? "animate-spin" : ""}`} />
            {gpsDetecting ? "Detecting GPS..." : "Auto-Detect My GPS"}
          </button>
        </div>

        <select
          data-testid="select-citizen-zone"
          value={selectedZoneId}
          onChange={(e) => handleZoneChange(e.target.value)}
          className="w-full px-3 py-2 rounded-lg bg-[#090A0F] border border-[#1E2438] text-white text-sm outline-none focus:border-[#0EA5E9] font-sans"
        >
          {all_zones.map((z) => (
            <option key={z.id} value={z.id} className="bg-[#131622] text-white">
              {z.name} (Risk: {z.risk_score} — {z.priority_tier?.split("—")[0]})
            </option>
          ))}
        </select>

        {gpsCoords && (
          <div className="text-[11px] font-mono text-emerald-400 flex items-center gap-1.5">
            <CheckCircle2 className="w-3 h-3" />
            GPS locked: {gpsCoords[0].toFixed(5)}, {gpsCoords[1].toFixed(5)}
            {gpsAccuracy != null && <span className="text-[#94A3B8]"> ± {gpsAccuracy}m</span>}
          </div>
        )}
      </div>

      {errorMsg && (
        <div
          data-testid="citizen-error-banner"
          className="p-3 rounded-lg bg-red-950/40 border border-red-500/50 text-red-300 text-xs font-mono flex items-start gap-2"
        >
          <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5" />
          <span>{errorMsg}</span>
        </div>
      )}

      {/* Live Mini Map — shows your position, shelter, and hazard-aware route */}
      {zone && shelter && (
        <div className="rounded-xl bg-[#131622] border border-[#1E2438] overflow-hidden">
          <div className="px-3 py-2 flex items-center justify-between text-xs font-mono border-b border-[#1E2438]">
            <span className="text-cyan-400 font-bold uppercase flex items-center gap-1.5">
              <MapPin className="w-3.5 h-3.5" />
              Your Live Evacuation Map
            </span>
            <span className="text-[#94A3B8]">
              {route?.live_road_data ? "Live OSRM road-following route" : "Straight-line fallback"}
            </span>
          </div>
          <div className="h-[260px] w-full" data-testid="citizen-mini-map">
            <MapContainer
              center={gpsCoords || zone.center_coord}
              zoom={13}
              scrollWheelZoom={false}
              className="h-full w-full"
            >
              <TileLayer
                attribution='&copy; OpenStreetMap'
                url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
              />
              {gpsCoords && (
                <>
                  <Marker position={gpsCoords} icon={citizenIcon}>
                    <Popup>You are here</Popup>
                  </Marker>
                  {gpsAccuracy && (
                    <Circle
                      center={gpsCoords}
                      radius={gpsAccuracy}
                      pathOptions={{ color: "#0EA5E9", fillOpacity: 0.1, weight: 1 }}
                    />
                  )}
                </>
              )}
              {!gpsCoords && zone?.center_coord && (
                <Marker position={zone.center_coord} icon={citizenIcon}>
                  <Popup>Your zone: {zone.name}</Popup>
                </Marker>
              )}
              <Marker position={shelter.coordinates} icon={shelterIcon}>
                <Popup>
                  <strong>{shelter.name}</strong>
                  <br />
                  {shelter.available_capacity} spaces available
                </Popup>
              </Marker>
              {route?.recommended?.polyline && (
                <Polyline
                  positions={route.recommended.polyline}
                  pathOptions={{ color: "#06B6D4", weight: 5, opacity: 0.9 }}
                />
              )}
            </MapContainer>
          </div>
        </div>
      )}

      {/* Safety Status Pill */}
      <div
        data-testid="citizen-safety-card"
        className={`p-5 rounded-xl border text-center space-y-2 shadow-2xl ${
          isCritical
            ? "bg-red-950/40 border-red-500/60 shadow-[0_0_25px_rgba(239,68,68,0.2)]"
            : isHigh
            ? "bg-orange-950/40 border-orange-500/60"
            : "bg-emerald-950/30 border-emerald-500/50"
        }`}
      >
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full font-mono text-xs font-bold uppercase tracking-wider bg-[#090A0F]/60 border border-white/10">
          {isCritical ? "🚨 IMMEDIATE EVACUATION REQUIRED" : isHigh ? "⚠️ PREPARE TO EVACUATE" : "✔ LOW RISK / STANDBY"}
        </div>
        <h2 className="text-xl sm:text-2xl font-black text-white">
          {zone?.name}
        </h2>
        <p className="text-xs sm:text-sm text-[#94A3B8] max-w-md mx-auto">
          {isCritical
            ? "River levels crossing danger threshold. Move immediately to your designated safe relief shelter via elevated corridor."
            : "Follow official advisories. Safe relief camp has reserved space for your sector."}
        </p>
      </div>

      {/* Nearest Safe Shelter Card */}
      {shelter && (
        <div className="p-4 rounded-xl bg-[#131622] border border-[#1E2438] space-y-3">
          <div className="flex items-center justify-between text-xs">
            <span className="font-mono text-emerald-400 font-bold uppercase flex items-center gap-1.5">
              <Home className="w-4 h-4" /> Nearest Safe Verified Shelter
            </span>
            <span className="px-2 py-0.5 rounded bg-emerald-500/20 text-emerald-400 font-mono text-xs font-bold">
              {shelter.available_capacity} SPACES AVAILABLE
            </span>
          </div>

          <div className="font-bold text-base text-white">{shelter.name}</div>

          <div className="grid grid-cols-3 gap-2 text-center text-xs font-mono pt-1">
            <div className="p-2 rounded bg-[#090A0F] border border-[#1E2438]">
              <div className="text-[#94A3B8] text-[10px]">Medical Aid</div>
              <div className="font-bold text-cyan-400">{shelter.medical_support ? "Active" : "Basic"}</div>
            </div>
            <div className="p-2 rounded bg-[#090A0F] border border-[#1E2438]">
              <div className="text-[#94A3B8] text-[10px]">Food/Water</div>
              <div className="font-bold text-emerald-400">{shelter.food_water_days} Days</div>
            </div>
            <div className="p-2 rounded bg-[#090A0F] border border-[#1E2438]">
              <div className="text-[#94A3B8] text-[10px]">Power Backup</div>
              <div className="font-bold text-white">GenSet OK</div>
            </div>
          </div>
        </div>
      )}

      {/* Recommended Route Step-by-Step */}
      {route?.recommended && (
        <div className="p-4 rounded-xl bg-[#131622] border border-cyan-500/40 space-y-3">
          <div className="flex items-center justify-between">
            <span className="text-xs font-mono font-bold text-cyan-400 uppercase flex items-center gap-1.5">
              <Navigation className="w-4 h-4" /> Safe Navigation Route
            </span>
            <span className="text-xs font-mono text-white">
              {route.recommended.distance_km} km ({route.recommended.estimated_time_mins} mins)
            </span>
          </div>

          <div className="p-3 rounded-lg bg-[#090A0F] border border-[#1E2438] space-y-1.5">
            <div className="font-bold text-sm text-white font-sans">
              {route.recommended.route_name}
            </div>
            <div className="text-xs text-emerald-400 font-sans">
              ✔ {route.recommended.why_selected}
            </div>
          </div>
        </div>
      )}

      {/* SOS Button & Emergency Action */}
      <div className="p-4 rounded-xl bg-[#131622] border border-[#1E2438] space-y-3">
        <button
          data-testid="btn-open-sos-modal"
          onClick={() => setSosModal(true)}
          className="w-full py-3 rounded-xl bg-[#FF3B30] hover:bg-[#FF3B30]/90 text-white font-black text-sm tracking-wider uppercase transition-all shadow-[0_0_20px_rgba(255,59,48,0.5)] flex items-center justify-center gap-2"
        >
          <LifeBuoy className="w-5 h-5 animate-spin" />
          Request Immediate SOS Rescue / Report Help
        </button>

        <div className="text-center text-xs font-mono text-[#64748B]">
          District Emergency Helpline: <strong>1077</strong> / NDRF Control: <strong>011-24363260</strong>
        </div>
      </div>

      {/* SOS Modal */}
      {sosModal && (
        <div className="fixed inset-0 z-50 bg-black/80 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="max-w-md w-full p-6 rounded-2xl bg-[#131622] border border-[#1E2438] space-y-4 shadow-2xl">
            <div className="flex items-center justify-between border-b border-[#1E2438] pb-3">
              <div className="font-bold text-sm text-white flex items-center gap-2">
                <LifeBuoy className="w-4 h-4 text-red-500" />
                Citizen SOS Emergency Request
              </div>
              <button
                onClick={() => setSosModal(false)}
                className="text-[#94A3B8] hover:text-white font-mono text-sm"
              >
                ✕
              </button>
            </div>

            {sosSent ? (
              <div className="p-4 rounded-lg bg-emerald-500/20 text-emerald-300 text-center font-mono text-xs space-y-2">
                <CheckCircle2 className="w-8 h-8 mx-auto text-emerald-400" />
                <div className="font-bold text-sm">SOS Broadcast Received</div>
                <div>Control Room and nearest NDRF unit notified with your coordinates.</div>
              </div>
            ) : (
              <form onSubmit={handleSosSubmit} className="space-y-3">
                <div className="space-y-1">
                  <label className="text-xs font-mono text-[#94A3B8]">Your Name</label>
                  <input
                    type="text"
                    required
                    data-testid="input-sos-name"
                    value={sosForm.name}
                    onChange={(e) => setSosForm({ ...sosForm, name: e.target.value })}
                    placeholder="e.g. Priya V."
                    className="w-full px-3 py-2 rounded bg-[#090A0F] border border-[#1E2438] text-white text-xs outline-none"
                  />
                </div>

                <div className="space-y-1">
                  <label className="text-xs font-mono text-[#94A3B8]">Phone Number</label>
                  <input
                    type="tel"
                    required
                    data-testid="input-sos-phone"
                    value={sosForm.phone}
                    onChange={(e) => setSosForm({ ...sosForm, phone: e.target.value })}
                    placeholder="+91-9876543210"
                    className="w-full px-3 py-2 rounded bg-[#090A0F] border border-[#1E2438] text-white text-xs outline-none"
                  />
                </div>

                <div className="grid grid-cols-2 gap-2">
                  <div className="space-y-1">
                    <label className="text-xs font-mono text-[#94A3B8]">People Needing Rescue</label>
                    <input
                      type="number"
                      min={1}
                      max={50}
                      value={sosForm.people}
                      onChange={(e) => setSosForm({ ...sosForm, people: e.target.value })}
                      className="w-full px-3 py-2 rounded bg-[#090A0F] border border-[#1E2438] text-white text-xs outline-none"
                    />
                  </div>
                  <div className="space-y-1">
                    <label className="text-xs font-mono text-[#94A3B8]">Emergency Type</label>
                    <select
                      value={sosForm.type}
                      onChange={(e) => setSosForm({ ...sosForm, type: e.target.value })}
                      className="w-full px-2 py-2 rounded bg-[#090A0F] border border-[#1E2438] text-white text-xs outline-none"
                    >
                      <option value="SOS_RESCUE">Trapped / Water Rising</option>
                      <option value="ROAD_BLOCKED">Road Submerged / Blocked</option>
                      <option value="SHELTER_FULL">Shelter Access Problem</option>
                    </select>
                  </div>
                </div>

                <div className="space-y-1">
                  <label className="text-xs font-mono text-[#94A3B8]">Current Location Details & Landmark</label>
                  <textarea
                    rows={2}
                    required
                    data-testid="input-sos-desc"
                    value={sosForm.description}
                    onChange={(e) => setSosForm({ ...sosForm, description: e.target.value })}
                    placeholder="e.g. Near Aluva Bridge, 1st floor house. Water level reached ground floor window."
                    className="w-full p-2.5 rounded bg-[#090A0F] border border-[#1E2438] text-white text-xs outline-none"
                  />
                </div>

                <button
                  type="submit"
                  data-testid="btn-submit-sos"
                  className="w-full py-2.5 rounded-lg bg-red-600 hover:bg-red-700 text-white font-bold text-xs font-mono uppercase transition-all shadow-[0_0_15px_rgba(220,38,38,0.5)]"
                >
                  Send Emergency Rescue Request
                </button>
              </form>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
