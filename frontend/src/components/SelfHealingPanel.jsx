import React from "react";
import { Zap, Shield, UserX, Activity, CheckCircle, Clock } from "lucide-react";

export default function SelfHealingPanel({ config, onToggle, logs = [], blockedCount = 0, disabledCount = 0 }) {
  const modules = [
    {
      id: "block_ip",
      label: "Automated IP Quarantine",
      desc: "Instantly blacklist source IPs exhibiting brute-force or SQL injection attacks at the firewall boundary.",
      icon: Shield,
      active: !!config.block_ip,
      count: blockedCount,
      countLabel: "Blocked IPs"
    },
    {
      id: "disable_user",
      label: "Session & Credential Suspension",
      desc: "Revoke IAM tokens and freeze accounts detected with impossible travel velocity.",
      icon: UserX,
      active: !!config.disable_user,
      count: disabledCount,
      countLabel: "Locked Accounts"
    },
    {
      id: "rate_limit",
      label: "Adaptive Rate-Limit Throttling",
      desc: "Apply dynamic leaky-bucket throttling against abusive API scraper patterns.",
      icon: Activity,
      active: !!config.rate_limit,
      count: null,
      countLabel: "Active"
    }
  ];

  return (
    <div className="space-y-6">
      {/* Toggles Grid */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {modules.map((m) => {
          const Icon = m.icon;
          return (
            <div
              key={m.id}
              className={`p-5 rounded-2xl border transition-all ${
                m.active
                  ? "bg-[#0d172e] border-sky-500/30 shadow-lg shadow-sky-950/20"
                  : "bg-[#0b1220] border-slate-800"
              }`}
            >
              <div className="flex items-start justify-between mb-4">
                <div
                  className={`p-2.5 rounded-xl ${
                    m.active
                      ? "bg-sky-500/10 text-sky-400 border border-sky-500/20"
                      : "bg-slate-800 text-slate-500 border border-slate-700/50"
                  }`}
                >
                  <Icon className="w-5 h-5" />
                </div>

                {/* Accessible switch toggle (using CSS transition to avoid layout/animate conflict) */}
                <button
                  type="button"
                  role="switch"
                  aria-checked={m.active}
                  aria-label={`Toggle ${m.label}`}
                  onClick={() => onToggle(m.id)}
                  className={`w-12 h-6 rounded-full transition-colors duration-200 relative focus:outline-none focus:ring-2 focus:ring-sky-400 ${
                    m.active ? "bg-sky-500" : "bg-slate-700"
                  }`}
                >
                  <span
                    className={`block w-4 h-4 bg-white rounded-full shadow-md transform transition-transform duration-200 absolute top-1 ${
                      m.active ? "translate-x-7" : "translate-x-1"
                    }`}
                  />
                </button>
              </div>

              <h4 className="text-sm font-bold text-white mb-1">{m.label}</h4>
              <p className="text-xs text-slate-400 leading-relaxed mb-4">{m.desc}</p>

              {m.count !== null && (
                <div className="pt-3 border-t border-slate-800/80 flex items-center justify-between text-xs">
                  <span className="text-slate-500">{m.countLabel}</span>
                  <span className="font-mono font-bold text-sky-400">{m.count} active</span>
                </div>
              )}
            </div>
          );
        })}
      </div>

      {/* Audit Log Table */}
      <div className="rounded-2xl border border-slate-800 bg-[#0d1527] p-5 shadow-md">
        <h3 className="text-sm font-bold text-white mb-4 flex items-center gap-2">
          <Zap className="w-4 h-4 text-sky-400" />
          <span>Remediation Audit Feed</span>
        </h3>

        {logs.length === 0 ? (
          <div className="py-8 text-center text-slate-500 text-xs border border-dashed border-slate-800 rounded-xl">
            No automated actions triggered yet. Enable policies above to begin self-healing.
          </div>
        ) : (
          <div className="space-y-2 max-h-[300px] overflow-y-auto pr-1">
            {logs.map((log, idx) => (
              <div
                key={log._id || idx}
                className="flex items-center justify-between p-3 rounded-xl bg-slate-900/50 border border-slate-800/60 text-xs"
              >
                <div className="flex items-center gap-3 min-w-0">
                  <div className="p-1.5 rounded-lg bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 shrink-0">
                    <CheckCircle className="w-3.5 h-3.5" />
                  </div>
                  <div className="truncate">
                    <span className="font-mono font-bold text-sky-300">{log.action}</span>
                    <span className="text-slate-400 mx-1.5">on</span>
                    <span className="font-mono text-white">{log.target}</span>
                  </div>
                </div>

                <div className="flex items-center gap-2 text-slate-500 font-mono text-[11px] shrink-0">
                  <Clock className="w-3 h-3" />
                  <span>{log.timestamp ? new Date(log.timestamp).toLocaleTimeString() : "Recent"}</span>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
