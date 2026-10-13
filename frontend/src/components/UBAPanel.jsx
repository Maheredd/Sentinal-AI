import React from "react";
import { UserCheck, MapPin, Clock, ShieldCheck, AlertTriangle } from "lucide-react";

export default function UBAPanel({ alerts = [] }) {
  // Find alerts with actual user accounts
  const userAlerts = alerts.filter(
    (a) => a.user && a.user !== "unknown" && a.user !== "root" && a.user !== "admin"
  );

  const targetAlert = userAlerts[0] || alerts.find((a) => a.user && a.user !== "unknown");

  if (!targetAlert) {
    return (
      <div className="bg-[#0d1527] border border-slate-800 rounded-2xl p-6 shadow-lg h-full flex flex-col justify-center items-center text-center">
        <div className="w-12 h-12 rounded-full bg-emerald-500/10 border border-emerald-500/20 flex items-center justify-center text-emerald-400 mb-3">
          <ShieldCheck className="w-6 h-6" />
        </div>
        <h3 className="text-sm font-bold text-white mb-1">User Behavior Baseline Normal</h3>
        <p className="text-xs text-slate-400 max-w-[280px] leading-relaxed">
          No identity velocity violations or out-of-band geographic access events detected across active accounts.
        </p>
      </div>
    );
  }

  const signals = targetAlert.signals || [];
  const hasTravelAnomaly = signals.includes("IMPOSSIBLE_TRAVEL");
  const hasNewLocation = signals.includes("NEW_LOCATION");
  const timestampMs = targetAlert.timestamp > 1e11 ? targetAlert.timestamp : targetAlert.timestamp * 1000;
  const accessTimeStr = new Date(timestampMs).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", second: "2-digit" });

  return (
    <div className="bg-[#0d1527] border border-slate-800 rounded-2xl p-5 shadow-lg space-y-4">
      <div className="flex items-center justify-between pb-3 border-b border-slate-800">
        <div className="flex items-center gap-2">
          <UserCheck className="w-4 h-4 text-sky-400" />
          <h3 className="text-sm font-bold text-white">User Behavior Analytics (UBA)</h3>
        </div>
        <span className="font-mono text-xs font-bold text-sky-300 px-2 py-0.5 rounded bg-sky-950/60 border border-sky-800">
          User: {targetAlert.user}
        </span>
      </div>

      <div className="space-y-3">
        {/* Geolocation check */}
        <div
          className={`p-3.5 rounded-xl border flex items-center justify-between text-xs ${
            hasTravelAnomaly
              ? "bg-rose-500/10 border-rose-500/30 text-rose-300"
              : hasNewLocation
              ? "bg-amber-500/10 border-amber-500/30 text-amber-300"
              : "bg-slate-800/40 border-slate-800 text-slate-300"
          }`}
        >
          <div className="flex items-center gap-2.5">
            <MapPin className="w-4 h-4 shrink-0 text-slate-400" />
            <div>
              <div className="font-semibold text-white">Current Access Location</div>
              <div className="text-[11px] text-slate-400">
                {targetAlert.flag || ""} {targetAlert.city ? `${targetAlert.city}, ` : ""}
                {targetAlert.country || "Unknown"}
              </div>
            </div>
          </div>

          <span
            className={`px-2 py-0.5 rounded text-[10px] font-bold uppercase ${
              hasTravelAnomaly
                ? "bg-rose-500 text-white"
                : hasNewLocation
                ? "bg-amber-500 text-slate-900"
                : "bg-emerald-500/20 text-emerald-400"
            }`}
          >
            {hasTravelAnomaly ? "IMPOSSIBLE VELOCITY" : hasNewLocation ? "NEW LOCATION" : "EXPECTED"}
          </span>
        </div>

        {/* Access Time check */}
        <div className="p-3.5 rounded-xl border border-slate-800 bg-slate-800/40 flex items-center justify-between text-xs text-slate-300">
          <div className="flex items-center gap-2.5">
            <Clock className="w-4 h-4 text-slate-400 shrink-0" />
            <div>
              <div className="font-semibold text-white">Event Ingestion Timestamp</div>
              <div className="text-[11px] text-slate-400 font-mono">{accessTimeStr}</div>
            </div>
          </div>

          <span className="px-2 py-0.5 rounded text-[10px] font-bold uppercase bg-sky-500/20 text-sky-300 border border-sky-500/30">
            RECORDED
          </span>
        </div>

        {/* Incident Signals Status */}
        <div className="p-3.5 rounded-xl border border-slate-800 bg-slate-900/60 text-xs space-y-1.5">
          <div className="text-slate-400 text-[11px] font-semibold uppercase tracking-wider">Signals Flagged</div>
          <div className="flex flex-wrap gap-1.5">
            {signals.map((sig) => (
              <span
                key={sig}
                className="font-mono text-[10px] px-2 py-0.5 rounded bg-slate-800 text-slate-300 border border-slate-700 font-medium"
              >
                {sig}
              </span>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
