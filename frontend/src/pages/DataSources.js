import React, { useState, useEffect } from "react";
import axios from "axios";
import { Database, RefreshCw, CheckCircle2, AlertTriangle, ShieldCheck, Server, Globe, ExternalLink } from "lucide-react";

export default function DataSources() {
  const [sources, setSources] = useState([]);
  const [loading, setLoading] = useState(true);
  const [syncing, setSyncing] = useState(false);
  const [syncNotice, setSyncNotice] = useState(null);
  const [errorMsg, setErrorMsg] = useState(null);
  const [sachetLive, setSachetLive] = useState(null);
  const [sachetLoading, setSachetLoading] = useState(false);

  const backendUrl = process.env.REACT_APP_BACKEND_URL || "";

  const fetchSources = async () => {
    try {
      const res = await axios.get(`${backendUrl}/api/data-sources`);
      setSources(res.data);
      setErrorMsg(null);
    } catch (e) {
      const detail = e.response?.data?.detail || e.message || "Unknown error";
      setErrorMsg(`Unable to load source status: ${detail}`);
    } finally {
      setLoading(false);
    }
  };

  const fetchSachetLive = async () => {
    setSachetLoading(true);
    try {
      const res = await axios.get(`${backendUrl}/api/alerts/sachet-live`);
      setSachetLive(res.data);
    } catch (e) {
      setSachetLive({ alerts: [], error: e.message, is_live: false });
    } finally {
      setSachetLoading(false);
    }
  };

  useEffect(() => {
    fetchSources();
    fetchSachetLive();
  }, []);

  const handleSync = async () => {
    setSyncing(true);
    setErrorMsg(null);
    try {
      const res = await axios.post(`${backendUrl}/api/data-sources/sync`);
      setSources(res.data.sources);
      setSyncNotice(res.data.notice);
      await fetchSachetLive();
    } catch (e) {
      const detail = e.response?.data?.detail || e.message || "Sync failed.";
      setErrorMsg(`Audit failed: ${detail}`);
    } finally {
      setSyncing(false);
    }
  };

  return (
    <div className="min-h-[calc(100vh-65px)] bg-[#090A0F] text-white py-8 px-4 sm:px-6 lg:px-8">
      <div className="max-w-6xl mx-auto space-y-6">
        {/* Header */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-[#1E2438] pb-6">
          <div>
            <div className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded bg-[#131622] text-[#0EA5E9] font-mono text-xs border border-[#1E2438]">
              <Database className="w-3.5 h-3.5" />
              Government API Integrity Monitor
            </div>
            <h1 className="text-3xl font-black tracking-tight text-white uppercase mt-1">
              Official Data Sources & Adapters
            </h1>
            <p className="text-sm text-[#94A3B8]">
              Transparent connection audit for India Meteorological Department (IMD), NDMA SACHET, and data.gov.in.
            </p>
          </div>

          <button
            data-testid="btn-sync-data-sources"
            onClick={handleSync}
            disabled={syncing}
            className="flex items-center gap-2 px-4 py-2 rounded-lg bg-[#1E2438] hover:bg-[#2E3650] text-white text-xs font-bold font-mono border border-[#2E3650] transition-all"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${syncing ? "animate-spin text-[#0EA5E9]" : ""}`} />
            {syncing ? "Auditing Connections..." : "Audit Feeds Now"}
          </button>
        </div>

        {/* Anti-Fake Policy Banner */}
        <div className="p-4 rounded-xl bg-[#131622] border border-[#1E2438] flex items-start gap-3">
          <ShieldCheck className="w-5 h-5 text-[#10B981] shrink-0 mt-0.5" />
          <div className="text-xs space-y-1">
            <strong className="text-white font-mono uppercase tracking-wide">
              SIH Anti-Fake Government Data Commitment:
            </strong>
            <p className="text-[#94A3B8] leading-relaxed">
              NIRVANA strictly adheres to official Indian government API protocols. When production API credentials are not yet configured in environment variables, the platform displays <strong>&ldquo;CONFIGURATION REQUIRED&rdquo;</strong> with the exact missing keys rather than fabricating fake telemetry and falsely claiming &ldquo;LIVE&rdquo;.
            </p>
          </div>
        </div>

        {errorMsg && (
          <div
            data-testid="data-sources-error-banner"
            className="p-3 rounded-lg bg-red-950/40 border border-red-500/50 text-red-300 text-xs font-mono flex items-start gap-2"
          >
            <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5" />
            <span>{errorMsg}</span>
          </div>
        )}

        {syncNotice && (
          <div className="p-3 rounded-lg bg-blue-500/10 border border-blue-500/30 text-blue-400 text-xs font-mono">
            {syncNotice}
          </div>
        )}

        {/* Sources Table */}
        <div className="rounded-xl bg-[#131622] border border-[#1E2438] overflow-hidden shadow-2xl">          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs" data-testid="data-sources-table">
              <thead className="bg-[#090A0F] text-[#94A3B8] font-mono uppercase border-b border-[#1E2438]">
                <tr>
                  <th className="p-3.5">Source & Agency</th>
                  <th className="p-3.5">Feed Type</th>
                  <th className="p-3.5">Status</th>
                  <th className="p-3.5">Last Sync</th>
                  <th className="p-3.5">Data Timestamp</th>
                  <th className="p-3.5">Configuration & Endpoint</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#1E2438]">
                {sources.map((src) => {
                  const isLive = src.status === "LIVE" || src.status === "CONNECTED";
                  return (
                    <tr key={src.source_key} className="hover:bg-[#1A1F30]/50 transition-colors">
                      <td className="p-3.5">
                        <div className="font-bold text-white text-sm">{src.name}</div>
                        <div className="text-[11px] font-mono text-[#64748B]">{src.source_key}</div>
                      </td>
                      <td className="p-3.5 font-mono text-[#94A3B8]">{src.source_type}</td>
                      <td className="p-3.5">
                        <span
                          data-testid={`badge-source-status-${src.source_key}`}
                          className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded font-mono font-bold text-[11px] ${
                            isLive
                              ? "bg-emerald-500/20 text-emerald-400 border border-emerald-500/40"
                              : "bg-amber-500/20 text-amber-400 border border-amber-500/40"
                          }`}
                        >
                          {isLive ? <CheckCircle2 className="w-3 h-3" /> : <AlertTriangle className="w-3 h-3" />}
                          {src.status === "CONFIG_REQUIRED" ? "CONFIG REQUIRED" : src.status}
                        </span>
                      </td>
                      <td className="p-3.5 font-mono text-white">{src.last_sync_time}</td>
                      <td className="p-3.5 font-mono text-[#94A3B8]">{src.data_timestamp}</td>
                      <td className="p-3.5 max-w-xs">
                        <div className="font-mono text-[10px] text-[#64748B] truncate">{src.endpoint_url}</div>
                        {src.error_message && (
                          <div className="text-[11px] text-amber-400 mt-1 leading-tight font-sans">
                            {src.error_message}
                          </div>
                        )}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>

        {/* Live NDMA SACHET Alerts */}
        <div className="rounded-xl bg-[#131622] border border-[#1E2438] shadow-2xl overflow-hidden">
          <div className="p-4 border-b border-[#1E2438] flex items-center justify-between">
            <div>
              <div className="font-bold text-sm text-white flex items-center gap-2">
                <Globe className="w-4 h-4 text-emerald-400" />
                Live NDMA SACHET CAP Feed
              </div>
              <div className="text-[11px] font-mono text-[#94A3B8]">
                Parsed directly from the public CAP RSS at sachet.ndma.gov.in — no fabrication.
              </div>
            </div>
            <button
              data-testid="btn-refresh-sachet"
              onClick={fetchSachetLive}
              disabled={sachetLoading}
              className="flex items-center gap-1.5 px-3 py-1.5 rounded bg-[#1E2438] hover:bg-[#2E3650] text-white text-xs font-mono border border-[#2E3650]"
            >
              <RefreshCw className={`w-3 h-3 ${sachetLoading ? "animate-spin text-emerald-400" : ""}`} />
              {sachetLoading ? "Fetching..." : "Refresh"}
            </button>
          </div>
          <div className="p-4">
            {sachetLive?.error ? (
              <div data-testid="sachet-error" className="p-3 rounded bg-red-950/40 border border-red-500/40 text-xs text-red-300 font-mono">
                <div className="font-bold text-red-400">Feed unavailable</div>
                <div>{sachetLive.error}</div>
              </div>
            ) : sachetLive?.alerts?.length ? (
              <div className="space-y-2 max-h-[360px] overflow-y-auto pr-1" data-testid="sachet-live-list">
                {sachetLive.alerts.map((a, i) => (
                  <div key={i} className="p-3 rounded-lg bg-[#090A0F] border border-[#1E2438] space-y-1">
                    <div className="flex items-start justify-between gap-2">
                      <div className="font-bold text-xs text-white leading-snug flex-1">{a.headline}</div>
                      {a.link && (
                        <a href={a.link} target="_blank" rel="noreferrer" className="text-cyan-400 hover:text-cyan-300 shrink-0">
                          <ExternalLink className="w-3.5 h-3.5" />
                        </a>
                      )}
                    </div>
                    <div className="text-[11px] text-[#94A3B8] font-mono">
                      {a.issued_time} · {a.disaster_type}
                    </div>
                    {a.description && (
                      <div className="text-[11px] text-[#CBD5E1] line-clamp-3">{a.description}</div>
                    )}
                  </div>
                ))}
              </div>
            ) : (
              <div className="text-xs text-[#94A3B8] font-mono py-4 text-center">
                No live SACHET alerts loaded yet.
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
