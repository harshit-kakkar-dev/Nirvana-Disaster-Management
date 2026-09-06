import React from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { useDistrict } from "../context/DistrictContext";
import { 
  ShieldAlert, 
  Radio, 
  MapPin, 
  Users, 
  Database, 
  BarChart3, 
  LogOut, 
  LogIn, 
  AlertTriangle,
  RefreshCw,
  Compass
} from "lucide-react";

export default function Navbar() {
  const { user, logout } = useAuth();
  const { district, setDistrict, districts, simulationState, escalateDisaster, resetSimulation, isEscalating } = useDistrict();
  const location = useLocation();
  const navigate = useNavigate();

  const handleLogout = async () => {
    await logout();
    navigate("/");
  };

  const navLinks = [
    { name: "Portal Hub", path: "/", icon: Compass, testId: "nav-portal-hub" },
    { name: "Control Room", path: "/control-room", icon: ShieldAlert, testId: "nav-control-room", roleRequired: ["admin"] },
    { name: "Field Responder", path: "/responder", icon: Radio, testId: "nav-responder", roleRequired: ["admin", "responder"] },
    { name: "Citizen Portal", path: "/citizen", icon: Users, testId: "nav-citizen" },
    { name: "Data Sources", path: "/data-sources", icon: Database, testId: "nav-data-sources" },
    { name: "Impact Analysis", path: "/impact-analysis", icon: BarChart3, testId: "nav-impact-analysis" },
  ];

  return (
    <header className="sticky top-0 z-50 bg-[#090A0F]/95 backdrop-blur-md border-b border-[#1E2438] px-4 py-2.5">
      <div className="max-w-7xl mx-auto flex flex-wrap items-center justify-between gap-3">
        {/* Brand & Mode */}
        <div className="flex items-center gap-3">
          <Link to="/" data-testid="nav-brand-logo" className="flex items-center gap-2 group">
            <div className="w-9 h-9 rounded-md bg-[#FF3B30] flex items-center justify-center text-white font-black text-lg shadow-[0_0_15px_rgba(255,59,48,0.5)]">
              R
            </div>
            <div>
              <div className="text-lg font-black tracking-wider text-white flex items-center gap-1.5">
                RAKSHA
                <span className="text-[10px] px-1.5 py-0.5 rounded bg-[#1E2438] text-[#94A3B8] font-mono font-medium border border-[#2E3650]">
                  SIH 2026
                </span>
              </div>
              <div className="text-[10px] text-[#94A3B8] font-mono tracking-tight -mt-0.5">
                Dynamic Multi-Hazard Evacuation & Emergency Response
              </div>
            </div>
          </Link>

          {/* Live vs Simulation Badge */}
          {simulationState.is_active ? (
            <div 
              data-testid="badge-simulation-mode" 
              className="hidden sm:flex items-center gap-1.5 px-2.5 py-1 rounded bg-[#F59E0B]/20 text-[#F59E0B] border border-[#F59E0B]/40 text-xs font-mono font-bold animate-pulse"
            >
              <AlertTriangle className="w-3.5 h-3.5" />
              SIMULATION — NOT REAL-WORLD DISPATCH
            </div>
          ) : (
            <div 
              data-testid="badge-live-mode" 
              className="hidden sm:flex items-center gap-1.5 px-2.5 py-1 rounded bg-[#10B981]/20 text-[#10B981] border border-[#10B981]/40 text-xs font-mono font-bold"
            >
              <span className="w-2 h-2 rounded-full bg-[#10B981] animate-ping" />
              LIVE MONITORING
            </div>
          )}
        </div>

        {/* Navigation Items */}
        <nav className="flex items-center gap-1 overflow-x-auto py-1">
          {navLinks.map((item) => {
            const Icon = item.icon;
            const isActive = location.pathname === item.path;
            return (
              <Link
                key={item.path}
                to={item.path}
                data-testid={item.testId}
                className={`flex items-center gap-1.5 px-3 py-1.5 rounded text-xs font-medium transition-all whitespace-nowrap ${
                  isActive
                    ? "bg-[#1E2438] text-white border border-[#3B82F6]/50 shadow-[0_0_10px_rgba(59,130,246,0.2)]"
                    : "text-[#94A3B8] hover:text-white hover:bg-[#131622]"
                }`}
              >
                <Icon className={`w-3.5 h-3.5 ${isActive ? "text-[#3B82F6]" : ""}`} />
                {item.name}
              </Link>
            );
          })}
        </nav>

        {/* District Switcher & Auth */}
        <div className="flex items-center gap-2">
          {/* District Selector */}
          <div className="flex items-center bg-[#131622] border border-[#1E2438] rounded px-2 py-1">
            <MapPin className="w-3.5 h-3.5 text-[#0EA5E9] mr-1.5 shrink-0" />
            <select
              data-testid="district-selector-dropdown"
              value={district}
              onChange={(e) => setDistrict(e.target.value)}
              className="bg-transparent text-xs text-white outline-none cursor-pointer font-mono"
            >
              {districts.map((d) => (
                <option key={d.id} value={d.id} className="bg-[#131622] text-white">
                  {d.name}
                </option>
              ))}
            </select>
          </div>

          {/* User / Login state */}
          {user ? (
            <div className="flex items-center gap-2">
              <div 
                data-testid="user-profile-badge" 
                className="hidden md:flex flex-col text-right"
              >
                <span className="text-xs font-bold text-white leading-none">{user.name || user.email}</span>
                <span className="text-[10px] text-[#94A3B8] font-mono uppercase leading-none mt-0.5">
                  {user.role} {user.unit_code ? `(${user.unit_code})` : ""}
                </span>
              </div>
              <button
                data-testid="btn-logout"
                onClick={handleLogout}
                title="Log Out"
                className="p-1.5 rounded bg-[#131622] hover:bg-[#FF3B30]/20 hover:text-[#FF3B30] text-[#94A3B8] border border-[#1E2438] transition-colors"
              >
                <LogOut className="w-4 h-4" />
              </button>
            </div>
          ) : (
            <Link
              to="/login"
              data-testid="btn-login-nav"
              className="flex items-center gap-1 px-3 py-1.5 rounded bg-[#FF3B30] hover:bg-[#FF3B30]/90 text-white text-xs font-bold transition-all shadow-[0_0_12px_rgba(255,59,48,0.4)]"
            >
              <LogIn className="w-3.5 h-3.5" />
              Sign In
            </Link>
          )}
        </div>
      </div>
    </header>
  );
}
