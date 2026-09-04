import React, { useEffect } from "react";
import { MapContainer, TileLayer, Polygon, Marker, Popup, Polyline, useMap } from "react-leaflet";
import L from "leaflet";
import { 
  ShieldAlert, 
  Home, 
  Navigation, 
  AlertOctagon, 
  Radio, 
  Users, 
  CheckCircle2, 
  Crosshair 
} from "lucide-react";

// Fix Leaflet marker icons with clean SVG div icons
const createCustomMarker = (color, label, type) => {
  return L.divIcon({
    className: "custom-leaflet-marker",
    html: `
      <div style="
        background-color: ${color};
        color: #FFFFFF;
        width: 32px;
        height: 32px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: bold;
        font-size: 11px;
        font-family: 'JetBrains Mono', monospace;
        border: 2px solid #FFFFFF;
        box-shadow: 0 4px 12px rgba(0,0,0,0.6);
        position: relative;
      ">
        ${label}
        ${type === 'responder' ? `<span style="position: absolute; top:-4px; right:-4px; width:10px; height:10px; background:#10B981; border-radius:50%; border:1px solid #fff; animation: ping 1.5s infinite;"></span>` : ''}
      </div>
    `,
    iconSize: [32, 32],
    iconAnchor: [16, 16],
    popupAnchor: [0, -16],
  });
};

function ChangeMapView({ center, zoom }) {
  const map = useMap();
  useEffect(() => {
    if (center && center.length === 2) {
      map.setView(center, zoom || 12);
    }
  }, [center, zoom, map]);
  return null;
}

export default function InteractiveGisMap({
  center = [10.08, 76.33],
  zoom = 12,
  zones = [],
  shelters = [],
  roads = [],
  routes = [],
  responders = [],
  selectedZone = null,
  selectedShelter = null,
  onSelectZone = () => {},
  onSelectShelter = () => {},
  className = "h-[500px] w-full rounded-lg overflow-hidden border border-[#1E2438]",
}) {
  const getZoneColor = (tier) => {
    if (tier?.includes("CRITICAL")) return "#FF3B30"; // Crimson Red
    if (tier?.includes("HIGH")) return "#F97316";     // Orange
    if (tier?.includes("MEDIUM")) return "#FACC15";   // Yellow
    return "#10B981";                                 // Emerald Green
  };

  return (
    <div className={className} data-testid="interactive-gis-map-container">
      <MapContainer
        center={center}
        zoom={zoom}
        scrollWheelZoom={true}
        className="h-full w-full"
      >
        <ChangeMapView center={center} zoom={zoom} />

        {/* Free Public OpenStreetMap Base Tiles with CSS Dark Filter */}
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          maxZoom={19}
          className="map-dark-tiles"
        />

        {/* 1. Zone Polygons */}
        {zones.map((zone) => {
          const color = getZoneColor(zone.priority_tier);
          const coords = zone.boundary_geojson?.coordinates?.[0]?.map((c) => [c[1], c[0]]) || [];
          if (!coords.length) return null;

          const isSelected = selectedZone?.id === zone.id;

          return (
            <Polygon
              key={zone.id}
              positions={coords}
              pathOptions={{
                color: color,
                fillColor: color,
                fillOpacity: isSelected ? 0.65 : 0.35,
                weight: isSelected ? 3 : 1.5,
                dashArray: zone.priority_tier?.includes("CRITICAL") ? "4, 4" : undefined,
              }}
              eventHandlers={{
                click: () => onSelectZone(zone),
              }}
            >
              <Popup>
                <div className="p-1 space-y-1.5 font-sans min-w-[200px]" data-testid={`popup-zone-${zone.id}`}>
                  <div className="flex items-center justify-between border-b border-[#1E2438] pb-1">
                    <span className="font-bold text-sm text-white">{zone.name}</span>
                    <span 
                      className="text-[10px] px-1.5 py-0.5 rounded font-mono font-bold"
                      style={{ backgroundColor: `${color}30`, color: color }}
                    >
                      RISK {zone.risk_score}
                    </span>
                  </div>
                  <div className="text-xs space-y-1 text-[#94A3B8]">
                    <div>Priority: <strong className="text-white">{zone.priority_tier}</strong></div>
                    <div>Population: <strong className="text-white">{zone.population?.toLocaleString()}</strong> ({zone.vulnerable_pop} vulnerable)</div>
                    <div>Water Depth: <strong className="text-white">{zone.flood_depth_m}m</strong> | Rain: <strong className="text-white">{zone.rainfall_mm}mm</strong></div>
                    <div>Elevation: <strong className="text-white">{zone.elevation_m}m</strong> | Impact Time: <strong className="text-white">{zone.time_to_impact_hrs}h</strong></div>
                  </div>
                  <button
                    data-testid={`btn-select-zone-popup-${zone.id}`}
                    onClick={() => onSelectZone(zone)}
                    className="w-full mt-1 py-1 rounded bg-[#3B82F6] hover:bg-[#2563EB] text-white text-xs font-bold"
                  >
                    Inspect Zone Evacuation Plan
                  </button>
                </div>
              </Popup>
            </Polygon>
          );
        })}

        {/* 2. Shelters Markers */}
        {shelters.map((s) => {
          const isFull = s.status === "FULL" || s.available_capacity <= 0;
          const isNear = s.status === "NEAR_CAPACITY";
          const markerColor = isFull ? "#EF4444" : isNear ? "#F59E0B" : "#10B981";

          return (
            <Marker
              key={s.id}
              position={s.coordinates}
              icon={createCustomMarker(markerColor, isFull ? "FULL" : "SH", "shelter")}
              eventHandlers={{
                click: () => onSelectShelter(s),
              }}
            >
              <Popup>
                <div className="p-1 space-y-1.5 font-sans min-w-[220px]" data-testid={`popup-shelter-${s.id}`}>
                  <div className="flex items-center justify-between border-b border-[#1E2438] pb-1">
                    <span className="font-bold text-sm text-white">{s.name}</span>
                    <span className={`text-[10px] px-1.5 py-0.5 rounded font-mono font-bold ${
                      isFull ? "bg-red-500/20 text-red-400" : "bg-green-500/20 text-green-400"
                    }`}>
                      {s.status}
                    </span>
                  </div>
                  <div className="text-xs space-y-1 text-[#94A3B8]">
                    <div>Capacity: <strong className="text-white">{s.current_occupancy} / {s.max_capacity}</strong> ({s.available_capacity} left)</div>
                    <div>Medical Support: <strong className="text-white">{s.medical_support ? "Yes (Full Trauma Aid)" : "Basic"}</strong></div>
                    <div>Food & Water: <strong className="text-white">{s.food_water_days} Days Reserve</strong></div>
                    <div>Accessibility Rating: <strong className="text-white">{s.accessibility_rating} / 5.0</strong></div>
                  </div>
                </div>
              </Popup>
            </Marker>
          );
        })}

        {/* 3. Roads & Blockages */}
        {roads.map((r) => {
          const isBlocked = r.is_blocked;
          return (
            <Polyline
              key={r.id}
              positions={r.coordinates_polyline}
              pathOptions={{
                color: isBlocked ? "#FF3B30" : "#3B82F6",
                weight: isBlocked ? 4 : 2,
                dashArray: isBlocked ? "6, 8" : undefined,
                opacity: isBlocked ? 0.9 : 0.6,
              }}
            >
              <Popup>
                <div className="p-1 text-xs space-y-1">
                  <div className="font-bold text-white">{r.name}</div>
                  <div className={isBlocked ? "text-red-400 font-bold" : "text-green-400 font-medium"}>
                    Status: {isBlocked ? `BLOCKED (${r.blockage_reason})` : "CLEAR & PASSABLE"}
                  </div>
                  {isBlocked && <div>Water Depth: <strong>{r.water_depth_cm}cm</strong></div>}
                </div>
              </Popup>
            </Polyline>
          );
        })}

        {/* 4. Active Routes */}
        {routes.map((rt, idx) => {
          const isRec = rt.is_recommended;
          return (
            <Polyline
              key={`rt-${idx}`}
              positions={rt.polyline}
              pathOptions={{
                color: isRec ? "#06B6D4" : "#DC2626",
                weight: isRec ? 5 : 2.5,
                opacity: isRec ? 0.95 : 0.6,
                dashArray: isRec ? "8, 6" : "2, 4",
              }}
            >
              <Popup>
                <div className="p-1 space-y-1 text-xs max-w-[220px]">
                  <div className="font-bold text-white">{rt.route_name}</div>
                  <div className="text-cyan-400 font-bold">
                    {isRec ? "RECOMMENDED SAFE ROUTE" : "UNSAFE ALTERNATIVE"}
                  </div>
                  <div>Distance: <strong>{rt.distance_km} km</strong> ({rt.estimated_time_mins} mins)</div>
                  <div className="text-[#94A3B8] italic">{rt.why_selected}</div>
                </div>
              </Popup>
            </Polyline>
          );
        })}

        {/* 5. Responders */}
        {responders.map((unit) => (
          <Marker
            key={unit.id}
            position={unit.current_location}
            icon={createCustomMarker("#8B5CF6", unit.unit_code, "responder")}
          >
            <Popup>
              <div className="p-1 space-y-1 text-xs">
                <div className="font-bold text-purple-400">Field Unit {unit.unit_code}</div>
                <div>Lead: <strong className="text-white">{unit.team_lead}</strong></div>
                <div>Status: <strong className="text-yellow-400">{unit.status}</strong></div>
                <div>Vehicle: <span className="text-[#94A3B8]">{unit.vehicle_type}</span></div>
                <div>Personnel: <strong className="text-white">{unit.personnel_count} Responders</strong></div>
              </div>
            </Popup>
          </Marker>
        ))}
      </MapContainer>
    </div>
  );
}
