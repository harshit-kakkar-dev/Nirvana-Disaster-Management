import React, { useState, useEffect } from "react";
import axios from "axios";
import { useDistrict } from "../context/DistrictContext";
import { BarChart3, TrendingUp, AlertTriangle, ShieldCheck, ArrowRight, Zap, RefreshCw } from "lucide-react";

export default function ImpactAnalysis() {
  const { district, simulationState } = useDistrict();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  const backendUrl = process.env.REACT_APP_BACKEND_URL || "";

  const fetchAnalytics = async () => {
    try {
      const res = await axios.get(`${backendUrl}/api/analytics/impact?district=${district}`);
      setData(res.data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchAnalytics();
  }, [district, simulationState.is_active]);

  if (loading || !data) {
    return (
      <div className="min-h-[calc(100vh-65px)] bg-[#090A0F] flex items-center justify-center text-[#94A3B8] font-mono">
        Computing controlled simulation metrics...
      </div>
    );
  }

  const { comparison, metrics_breakdown } = data;

  return (
    <div className="min-h-[calc(100vh-65px)] bg-[#090A0F] text-white py-8 px-4 sm:px-6 lg:px-8">
      <div className="max-w-6xl mx-auto space-y-6">
        {/* Header */}
        <div className="border-b border-[#1E2438] pb-6">
          <div className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded bg-[#131622] text-[#0EA5E9] font-mono text-xs border border-[#1E2438]">
            <BarChart3 className="w-3.5 h-3.5" />
            Controlled Prototype Simulation Evaluation
          </div>
          <h1 className="text-3xl font-black tracking-tight text-white uppercase mt-1">
            Dynamic Replanning Impact Analysis
          </h1>
          <p className="text-sm text-[#94A3B8]">
            Verifiable simulation output comparing traditional static pre-disaster plans against RAKSHA&apos;s continuous decision loop.
          </p>
        </div>

        {/* Simulation State Pill */}
        <div className="p-4 rounded-xl bg-[#131622] border border-[#1E2438] flex flex-col sm:flex-row items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <Zap className="w-5 h-5 text-amber-400" />
            <div>
              <div className="text-xs font-mono font-bold text-white">
                Scenario: {data.scenario} ({district})
              </div>
              <div className="text-xs text-[#94A3B8]">
                Mode: {data.is_simulation_active ? "⚡ DISASTER ESCALATION ACTIVE (Dam Release + Blockages)" : "BASELINE OFFICIAL STATE"}
              </div>
            </div>
          </div>
          <span className="text-[11px] font-mono px-3 py-1 rounded bg-[#090A0F] border border-[#1E2438] text-[#94A3B8]">
            Controlled Prototype Simulation
          </span>
        </div>

        {/* Side by Side Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* Static Plan Card */}
          <div className="p-6 rounded-xl bg-red-950/20 border border-red-500/30 space-y-4">
            <div className="flex items-center justify-between">
              <span className="text-xs font-mono font-bold uppercase text-red-400">Traditional Method</span>
              <AlertTriangle className="w-4 h-4 text-red-400" />
            </div>
            <h2 className="text-xl font-black text-white">{comparison.static_system.label}</h2>
            <p className="text-xs text-[#94A3B8]">{comparison.static_system.description}</p>
            <div className="space-y-3 pt-2 font-mono">
              <div className="flex justify-between border-b border-[#1E2438] pb-1.5 text-xs">
                <span className="text-[#94A3B8]">Est. Evacuation Time:</span>
                <span className="font-bold text-red-400">{comparison.static_system.evacuation_time_hrs} Hours</span>
              </div>
              <div className="flex justify-between border-b border-[#1E2438] pb-1.5 text-xs">
                <span className="text-[#94A3B8]">Trapped on Submerged Roads:</span>
                <span className="font-bold text-red-400">{comparison.static_system.trapped_in_flood_roads_est} Evacuees</span>
              </div>
              <div className="flex justify-between border-b border-[#1E2438] pb-1.5 text-xs">
                <span className="text-[#94A3B8]">Shelter Overload Bottlenecks:</span>
                <span className="font-bold text-red-400">{comparison.static_system.shelter_overload_incidents} Camps Overflown</span>
              </div>
              <div className="flex justify-between text-xs">
                <span className="text-[#94A3B8]">Avg. Evac Route Risk:</span>
                <span className="font-bold text-red-400">{comparison.static_system.avg_route_risk_score} / 100</span>
              </div>
            </div>
          </div>

          {/* NIRVANA Dynamic Card */}
          <div className="p-6 rounded-xl bg-emerald-950/20 border border-emerald-500/40 space-y-4 shadow-[0_0_30px_rgba(16,185,129,0.1)]">
            <div className="flex items-center justify-between">
              <span className="text-xs font-mono font-bold uppercase text-emerald-400">RAKSHA Continuous Loop</span>
              <ShieldCheck className="w-4 h-4 text-emerald-400" />
            </div>
            // <h2 className="text-xl font-black text-white">{comparisons.nirvana_dynamic.label}</h2>
            <h2 className="text-xl font-black text-white">RAKSHA Dynamic Replanning</h2>
            <p className="text-xs text-[#94A3B8]">{comparison.nirvana_dynamic.description}</p>
            <div className="space-y-3 pt-2 font-mono">
              <div className="flex justify-between border-b border-[#1E2438] pb-1.5 text-xs">
                <span className="text-[#94A3B8]">Est. Evacuation Time:</span>
                <span className="font-bold text-emerald-400">{comparison.nirvana_dynamic.evacuation_time_hrs} Hours</span>
              </div>
              <div className="flex justify-between border-b border-[#1E2438] pb-1.5 text-xs">
                <span className="text-[#94A3B8]">Trapped on Submerged Roads:</span>
                <span className="font-bold text-emerald-400">{comparison.nirvana_dynamic.trapped_in_flood_roads_est} (Zero Trap)</span>
              </div>
              <div className="flex justify-between border-b border-[#1E2438] pb-1.5 text-xs">
                <span className="text-[#94A3B8]">Shelter Overload Bottlenecks:</span>
                <span className="font-bold text-emerald-400">{comparison.nirvana_dynamic.shelter_overload_incidents} (Auto-Reallocated)</span>
              </div>
              <div className="flex justify-between text-xs">
                <span className="text-[#94A3B8]">Avg. Evac Route Risk:</span>
                <span className="font-bold text-emerald-400">{comparison.nirvana_dynamic.avg_route_risk_score} / 100</span>
              </div>
            </div>
          </div>
        </div>

        {/* Metrics Table */}
        <div className="rounded-xl bg-[#131622] border border-[#1E2438] overflow-hidden">
          <div className="p-4 bg-[#090A0F] border-b border-[#1E2438] font-bold text-sm text-white">
            Comparative Simulation Decision Metrics
          </div>
          <table className="w-full text-left text-xs" data-testid="impact-metrics-table">
            <thead className="bg-[#090A0F] text-[#94A3B8] font-mono uppercase">
              <tr>
                <th className="p-3">Performance Dimension</th>
                <th className="p-3 text-red-400">Static Plan (Pre-Disaster)</th>
                <th className="p-3 text-emerald-400">RAKSHA Dynamic Replanning</th>
                <th className="p-3 text-cyan-400">Measured Advantage</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#1E2438] font-mono">
              {metrics_breakdown.map((m, idx) => (
                <tr key={idx} className="hover:bg-[#1A1F30]/50">
                  <td className="p-3 font-bold text-white font-sans">{m.metric}</td>
                  <td className="p-3 text-red-400">{m.static}</td>
                  <td className="p-3 text-emerald-400 font-bold">{m.nirvana}</td>
                  <td className="p-3 text-cyan-400 font-bold">{m.delta}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div className="text-center text-[11px] font-mono text-[#64748B]">
          {data.disclaimer}
        </div>
      </div>
    </div>
  );
}
