import React from "react";
import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { useDistrict } from "../context/DistrictContext";
import { 
  ShieldAlert, 
  Radio, 
  Users, 
  Database, 
  BarChart3, 
  ArrowRight, 
  Sparkles, 
  AlertTriangle, 
  CheckCircle2, 
  Layers, 
  Cpu, 
  Activity 
} from "lucide-react";

export default function PortalSelector() {
  const { user } = useAuth();
  const { district, simulationState, escalateDisaster, resetSimulation, isEscalating } = useDistrict();

  const portals = [
    {
      id: "control-room",
      title: "Control Room Command Center",
      subtitle: "State & District Disaster Management Authorities (SDMA / DDMA)",
      description: "Full multi-hazard GIS map, automated risk scoring, real-time shelter reallocation, road blockage controls, and one-click dynamic disaster replanning.",
      icon: ShieldAlert,
      link: "/control-room",
      color: "from-red-600/20 to-orange-600/10 border-red-500/40 text-red-400",
      badge: "Command Authority",
      roleNeeded: "Admin / Director",
      testId: "portal-card-control-room"
    },
    {
      id: "responder",
      title: "Field Responder Mobile Console",
      subtitle: "NDRF, SDRF & Fire Service Rescue Units",
      description: "Live GPS telemetry, assigned priority zone, hazard-filtered safe routing bypassing submerged roads, and real-time status dispatch.",
      icon: Radio,
      link: "/responder",
      color: "from-purple-600/20 to-indigo-600/10 border-purple-500/40 text-purple-400",
      badge: "Quick Response Unit",
      roleNeeded: "Field Unit (R-05)",
      testId: "portal-card-responder"
    },
    {
      id: "citizen",
      title: "Citizen Emergency Safety Portal",
      subtitle: "General Public & Evacuees",
      description: "Zero-confusion mobile portal with GPS auto-location, official government alerts, nearest verified safe shelter with live capacity, and SOS reporting.",
      icon: Users,
      link: "/citizen",
      color: "from-emerald-600/20 to-teal-600/10 border-emerald-500/40 text-emerald-400",
      badge: "Public Access",
      roleNeeded: "Open to All Citizens",
      testId: "portal-card-citizen"
    },
    {
      id: "data-sources",
      title: "Official Government Data Feeds",
      subtitle: "IMD, NDMA SACHET & data.gov.in Integrity Hub",
      description: "Audited integration monitor displaying connection status, sync timestamps, and explicit configuration notices without fabricated live data.",
      icon: Database,
      link: "/data-sources",
      color: "from-blue-600/20 to-cyan-600/10 border-blue-500/40 text-blue-400",
      badge: "Integrity Audit",
      roleNeeded: "All Roles",
      testId: "portal-card-data-sources"
    },
    {
      id: "impact-analysis",
      title: "Dynamic Replanning Impact Analysis",
      subtitle: "Controlled Prototype Comparison Engine",
      description: "Side-by-side evaluation of Traditional Static Disaster Plans vs RAKSHA Dynamic Continuous Replanning during sudden dam breach escalation.",
      icon: BarChart3,
      link: "/impact-analysis",
      color: "from-amber-600/20 to-yellow-600/10 border-amber-500/40 text-amber-400",
      badge: "SIH Evaluation",
      roleNeeded: "Hackathon Judges",
      testId: "portal-card-impact"
    }
  ];

  return (
    <div className="min-h-[calc(100vh-65px)] bg-[#090A0F] text-white py-8 px-4 sm:px-6 lg:px-8">
      <div className="max-w-6xl mx-auto space-y-8">
        {/* Hero Section */}
        <div className="text-center space-y-4 max-w-3xl mx-auto">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-[#131622] border border-[#1E2438] text-xs font-mono text-[#0EA5E9]">
            <Sparkles className="w-3.5 h-3.5 text-[#0EA5E9]" />
            Smart India Hackathon 2026 Prototype
          </div>
          <h1 className="text-4xl sm:text-5xl lg:text-6xl font-black tracking-tight text-white uppercase">
            RAKSHA
          </h1>
          <p className="text-sm sm:text-base font-mono text-[#0EA5E9]">
            Real-time Adaptive Knowledge for Safety & Hazard Assessment
          </p>
          <p className="text-lg sm:text-xl font-medium text-[#94A3B8]">
            Dynamic Multi-Hazard Evacuation & Emergency Response Platform
          </p>
          <p className="text-sm text-[#64748B] italic max-w-xl mx-auto font-mono">
            &ldquo;Don&apos;t plan once. Replan as the disaster changes.&rdquo;
          </p>
        </div>

        {/* Dynamic Replanning Quick Tour Bar */}
        <div className="p-4 rounded-xl bg-[#131622] border border-[#1E2438] shadow-2xl flex flex-col md:flex-row items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-lg bg-[#FF3B30]/20 border border-[#FF3B30]/40 flex items-center justify-center text-[#FF3B30]">
              <Activity className="w-5 h-5" />
            </div>
            <div>
              <div className="font-bold text-sm text-white flex items-center gap-2">
                Active Scenario: <span className="text-[#0EA5E9] font-mono">{district} Basin</span>
                {simulationState.is_active && (
                  <span className="px-2 py-0.5 rounded bg-[#F59E0B]/20 text-[#F59E0B] text-[10px] font-mono font-bold border border-[#F59E0B]/40 animate-pulse">
                    ESCALATED SIMULATION
                  </span>
                )}
              </div>
              <div className="text-xs text-[#94A3B8]">
                Continuous decision loop: Official Data → Hazard State → Dynamic Risk → Zone Priority → Shelter Allocation → Safe Route → Replanning.
              </div>
            </div>
          </div>

          <div className="flex items-center gap-2 w-full md:w-auto">
            {simulationState.is_active ? (
              <button
                data-testid="btn-reset-simulation-hub"
                onClick={resetSimulation}
                disabled={isEscalating}
                className="w-full md:w-auto px-4 py-2 rounded-lg bg-[#1E2438] hover:bg-[#2E3650] text-white text-xs font-bold font-mono transition-all border border-[#2E3650]"
              >
                {isEscalating ? "Resetting..." : "🔄 Reset to Baseline"}
              </button>
            ) : (
              <button
                data-testid="btn-escalate-simulation-hub"
                onClick={escalateDisaster}
                disabled={isEscalating}
                className="w-full md:w-auto px-4 py-2 rounded-lg bg-[#FF3B30] hover:bg-[#FF3B30]/90 text-white text-xs font-bold font-mono transition-all shadow-[0_0_15px_rgba(255,59,48,0.4)] flex items-center justify-center gap-2"
              >
                <AlertTriangle className="w-4 h-4" />
                {isEscalating ? "Simulating..." : "⚡ Simulate Disaster Escalation"}
              </button>
            )}
          </div>
        </div>

        {/* Portal Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
          {portals.map((portal) => {
            const Icon = portal.icon;
            return (
              <Link
                key={portal.id}
                to={portal.link}
                data-testid={portal.testId}
                className={`group relative p-6 rounded-xl bg-gradient-to-br ${portal.color} bg-[#131622] border transition-all duration-300 hover:scale-[1.02] hover:shadow-[0_8px_30px_rgba(0,0,0,0.6)] flex flex-col justify-between`}
              >
                <div className="space-y-3">
                  <div className="flex items-center justify-between">
                    <div className="w-12 h-12 rounded-lg bg-[#090A0F] border border-[#1E2438] flex items-center justify-center group-hover:border-white/30 transition-colors">
                      <Icon className="w-6 h-6" />
                    </div>
                    <span className="text-[11px] font-mono font-bold px-2 py-0.5 rounded bg-[#090A0F]/80 border border-[#1E2438] text-[#94A3B8]">
                      {portal.badge}
                    </span>
                  </div>

                  <div>
                    <h2 className="text-xl font-bold text-white group-hover:text-cyan-300 transition-colors">
                      {portal.title}
                    </h2>
                    <p className="text-xs font-mono text-[#94A3B8] mt-0.5">
                      {portal.subtitle}
                    </p>
                  </div>

                  <p className="text-xs text-[#94A3B8] leading-relaxed">
                    {portal.description}
                  </p>
                </div>

                <div className="mt-6 pt-3 border-t border-[#1E2438]/80 flex items-center justify-between text-xs">
                  <span className="font-mono text-[11px] text-[#64748B]">
                    Role: {portal.roleNeeded}
                  </span>
                  <div className="flex items-center gap-1 font-bold text-white group-hover:translate-x-1 transition-transform">
                    Enter Portal
                    <ArrowRight className="w-3.5 h-3.5" />
                  </div>
                </div>
              </Link>
            );
          })}
        </div>

        {/* Judge Demo Info Banner */}
        <div className="p-4 rounded-xl bg-[#131622]/60 border border-[#1E2438] text-xs text-[#94A3B8] flex flex-col sm:flex-row items-center justify-between gap-3">
          <div className="flex items-center gap-2">
            <CheckCircle2 className="w-4 h-4 text-[#10B981] shrink-0" />
            <span>
              <strong>Judge Quick Demo Sequence:</strong> Control Room → Simulate Escalation → Observe Zone & Route changes → Check Field Responder & Citizen views.
            </span>
          </div>
          <Link
            to="/control-room"
            data-testid="btn-start-demo-flow"
            className="px-3 py-1.5 rounded bg-[#0EA5E9] hover:bg-[#0284C7] text-white font-bold whitespace-nowrap shadow-[0_0_10px_rgba(14,165,233,0.3)]"
          >
            Launch Command Center &rarr;
          </Link>
        </div>
      </div>
    </div>
  );
}
