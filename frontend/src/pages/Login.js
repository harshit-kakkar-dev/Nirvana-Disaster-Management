import React, { useState } from "react";
import { useNavigate, useLocation } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { ShieldAlert, LogIn, Key, Mail, Lock, AlertCircle } from "lucide-react";

export default function Login() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const { login } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const user = await login(email, password);
      if (user.role === "admin") {
        navigate("/control-room");
      } else if (user.role === "responder") {
        navigate("/responder");
      } else {
        navigate("/citizen");
      }
    } catch (err) {
      const detail = err.response?.data?.detail;
      setError(
        typeof detail === "string"
          ? detail
          : "Authentication failed. Please check your credentials."
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-[calc(100vh-65px)] bg-[#090A0F] flex items-center justify-center p-4">
      <div className="max-w-md w-full space-y-6">
        {/* Header */}
        <div className="text-center space-y-2">
          <div className="w-12 h-12 rounded-xl bg-[#FF3B30] text-white flex items-center justify-center mx-auto shadow-[0_0_20px_rgba(255,59,48,0.5)] font-black text-2xl">
            N
          </div>
          <h1 className="text-2xl font-black tracking-tight text-white uppercase">
            NIRVANA Portal Access
          </h1>
          <p className="text-xs font-mono text-[#94A3B8]">
            Government Disaster Decision-Support System
          </p>
        </div>

        {/* Demo Credentials Pill for Judges */}
        <div className="p-3.5 rounded-lg bg-[#131622] border border-[#1E2438] text-xs space-y-2">
          <div className="flex items-center gap-1.5 font-bold text-[#0EA5E9] font-mono uppercase tracking-wider">
            <Key className="w-3.5 h-3.5" />
            Judge Demo Accounts Reference
          </div>
          <div className="grid grid-cols-1 gap-1.5 font-mono text-[11px] text-[#94A3B8]">
            <div className="p-1.5 rounded bg-[#090A0F] border border-[#1E2438]/80">
              <strong className="text-white">Control Room:</strong> admin@nirvana.gov.in / AdminPassword@123
            </div>
            <div className="p-1.5 rounded bg-[#090A0F] border border-[#1E2438]/80">
              <strong className="text-white">Field Responder:</strong> responder@nirvana.gov.in / ResponderPass@123
            </div>
            <div className="p-1.5 rounded bg-[#090A0F] border border-[#1E2438]/80">
              <strong className="text-white">Citizen Portal:</strong> citizen@nirvana.gov.in / CitizenPass@123
            </div>
          </div>
        </div>

        {/* Login Form */}
        <form
          onSubmit={handleSubmit}
          data-testid="form-login"
          className="p-6 rounded-xl bg-[#131622] border border-[#1E2438] space-y-4 shadow-xl"
        >
          {error && (
            <div
              data-testid="login-error-alert"
              className="p-3 rounded bg-red-500/20 border border-red-500/40 text-red-400 text-xs flex items-center gap-2"
            >
              <AlertCircle className="w-4 h-4 shrink-0" />
              <span>{error}</span>
            </div>
          )}

          <div className="space-y-1">
            <label className="text-xs font-mono text-[#94A3B8] flex items-center gap-1">
              <Mail className="w-3.5 h-3.5" /> Email Address
            </label>
            <input
              type="email"
              required
              data-testid="input-login-email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="e.g. admin@nirvana.gov.in"
              className="w-full px-3 py-2 rounded bg-[#090A0F] border border-[#1E2438] text-white text-sm outline-none focus:border-[#0EA5E9] transition-colors"
            />
          </div>

          <div className="space-y-1">
            <label className="text-xs font-mono text-[#94A3B8] flex items-center gap-1">
              <Lock className="w-3.5 h-3.5" /> Password
            </label>
            <input
              type="password"
              required
              data-testid="input-login-password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••••••"
              className="w-full px-3 py-2 rounded bg-[#090A0F] border border-[#1E2438] text-white text-sm outline-none focus:border-[#0EA5E9] transition-colors"
            />
          </div>

          <button
            type="submit"
            disabled={loading}
            data-testid="btn-login-submit"
            className="w-full py-2.5 rounded-lg bg-[#FF3B30] hover:bg-[#FF3B30]/90 text-white font-bold text-sm transition-all shadow-[0_0_15px_rgba(255,59,48,0.4)] flex items-center justify-center gap-2"
          >
            <LogIn className="w-4 h-4" />
            {loading ? "Verifying..." : "Authenticate & Enter"}
          </button>
        </form>
      </div>
    </div>
  );
}
