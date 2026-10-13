import React, { useState } from "react";
import { Sparkles, ShieldCheck, Play, Loader2, Clock, MapPin, Network, User } from "lucide-react";
import { executeHealing } from "../api";

export default function AlertDetail({ alert, onRemediated }) {
  const [executing, setExecuting] = useState(false);
  const [remediated, setRemediated] = useState(alert.remediated || false);
  const [message, setMessage] = useState(null);

  const handleExecute = async () => {
    if (remediated || executing || !alert._id) return;
    setExecuting(true);
    try {
      const res = await executeHealing(alert._id);
      if (res && res.status === "SUCCESS") {
        setRemediated(true);
        setMessage(res.message || "Remediation executed successfully.");
        if (onRemediated) onRemediated(alert._id);
      } else {
        setMessage(res?.message || "Execution failed.");
      }
    } catch (err) {
      setMessage("Failed to trigger playbook execution.");
    } finally {
      setExecuting(false);
    }
  };

  // Derive dynamic contributing factors from signals & risk
  const signals = alert.signals || [];
  const risk = alert.risk_score || 0;
  const factors = [];
  if (signals.includes("SQL_INJECTION")) factors.push("SQL Injection pattern in body/query");
  if (signals.includes("BRUTE_FORCE")) factors.push("Exceeded 5 failed login attempts in 60s");
  if (signals.includes("FAILED_LOGIN")) factors.push("Authentication failure");
  if (signals.includes("API_ABUSE")) factors.push("High-frequency API burst exceeding rate limit");
  if (signals.includes("IMPOSSIBLE_TRAVEL")) factors.push("Geographic distance anomaly (impossible velocity)");
  if (signals.includes("NEW_LOCATION")) factors.push("Unrecognized origin country for user account");
  if (risk >= 70) factors.push("High ML Anomaly confidence weight (+40)");
  else if (risk >= 40) factors.push("Moderate ML Anomaly deviation (+25)");

  // Playbook recommendation based on signals
  const getPlaybookTitle = () => {
    if (signals.includes("SQL_INJECTION")) return "Playbook: Block Origin IP & WAF Input Filter";
    if (signals.includes("BRUTE_FORCE")) return "Playbook: Firewall IP Isolation & Enforce 2FA";
    if (signals.includes("API_ABUSE")) return "Playbook: Dynamic Rate-Limiter Throttling";
    if (signals.includes("IMPOSSIBLE_TRAVEL")) return "Playbook: Terminate Active Sessions & Lock Account";
    return "Playbook: Autonomous Security Incident Remediation";
  };

  return (
    <div className="p-6 bg-[#090f1d] border-t border-[#1e2e4f] space-y-6">
      {/* Incident Summary Card */}
      <div className="bg-[#0f172a] rounded-xl border border-sky-500/20 p-5 shadow-inner">
        <div className="flex items-center gap-2 text-sky-400 font-bold text-sm mb-3">
          <Sparkles className="w-4 h-4 text-sky-400 animate-pulse" />
          <span>Gemini Autonomous Incident Report</span>
        </div>
        <div className="text-slate-300 text-sm leading-relaxed whitespace-pre-wrap font-sans">
          {alert.summary || "Generating AI incident analysis and technical root cause..."}
        </div>
      </div>

      {/* Grid: Context & Contributing Factors */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* Incident Context Details */}
        <div className="bg-[#0f172a]/60 rounded-xl border border-slate-800 p-4 space-y-3 text-xs">
          <h4 className="text-slate-400 font-bold uppercase tracking-wider mb-2">Telemetry Context</h4>
          <div className="flex items-center gap-2 text-slate-300">
            <User className="w-3.5 h-3.5 text-slate-500" />
            <span className="text-slate-400">Account:</span>
            <span className="font-mono text-white font-semibold">{alert.user || "unknown"}</span>
          </div>
          <div className="flex items-center gap-2 text-slate-300">
            <Network className="w-3.5 h-3.5 text-slate-500" />
            <span className="text-slate-400">IP / ISP:</span>
            <span className="font-mono text-white font-semibold">{alert.ip}</span>
            <span className="text-slate-500">({alert.isp || "Unknown ISP"})</span>
          </div>
          <div className="flex items-center gap-2 text-slate-300">
            <MapPin className="w-3.5 h-3.5 text-slate-500" />
            <span className="text-slate-400">Location:</span>
            <span>{alert.flag || "🌐"} {alert.city ? `${alert.city}, ` : ""}{alert.country || "Unknown Country"}</span>
          </div>
          <div className="flex items-center gap-2 text-slate-300">
            <Clock className="w-3.5 h-3.5 text-slate-500" />
            <span className="text-slate-400">Events Correlated:</span>
            <span className="font-mono text-sky-400 font-bold">{alert.event_count || 1} hits grouped</span>
          </div>
        </div>

        {/* Contributing Factors */}
        <div className="bg-[#0f172a]/60 rounded-xl border border-slate-800 p-4 space-y-2">
          <h4 className="text-slate-400 font-bold uppercase tracking-wider text-xs mb-2">Contributing Factors</h4>
          <div className="flex flex-col gap-2">
            {factors.length > 0 ? (
              factors.map((f, i) => (
                <div key={i} className="flex items-center gap-2 text-xs text-indigo-300 bg-indigo-500/10 border border-indigo-500/20 px-3 py-1.5 rounded-lg font-medium">
                  <span className="w-1.5 h-1.5 rounded-full bg-indigo-400" />
                  <span>{f}</span>
                </div>
              ))
            ) : (
              <span className="text-xs text-slate-500">No rule anomalies recorded</span>
            )}
          </div>
        </div>
      </div>

      {/* Playbook Action Row */}
      <div className="pt-4 border-t border-slate-800 flex flex-wrap items-center justify-between gap-4">
        <div>
          <div className="text-xs text-slate-400 font-medium">Automated Response Playbook</div>
          <div className={`font-semibold text-sm ${remediated ? 'text-emerald-400' : 'text-sky-300'}`}>
            {getPlaybookTitle()}
          </div>
          {message && (
            <div className="text-xs text-emerald-400 mt-1">{message}</div>
          )}
        </div>

        <button
          onClick={handleExecute}
          disabled={remediated || executing}
          className={`px-6 py-2.5 rounded-xl font-bold text-xs uppercase tracking-wider flex items-center gap-2 transition-all focus:outline-none focus:ring-2 focus:ring-sky-400 ${
            remediated
              ? 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/40 cursor-not-allowed'
              : executing
              ? 'bg-sky-600/50 text-white cursor-wait'
              : 'bg-sky-600 hover:bg-sky-500 text-white shadow-lg shadow-sky-600/30 active:scale-95'
          }`}
        >
          {executing ? (
            <>
              <Loader2 className="w-3.5 h-3.5 animate-spin" />
              <span>Executing...</span>
            </>
          ) : remediated ? (
            <>
              <ShieldCheck className="w-4 h-4 text-emerald-400" />
              <span>Playbook Executed</span>
            </>
          ) : (
            <>
              <Play className="w-3.5 h-3.5" />
              <span>Execute Playbook</span>
            </>
          )}
        </button>
      </div>
    </div>
  );
}
