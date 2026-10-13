import React, { useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { ChevronDown } from "lucide-react";
import AlertDetail from "./AlertDetail";
import { severityConfig } from "../utils/severity";

function formatRelativeTime(timestamp) {
  if (!timestamp) return "just now";
  const now = Date.now();
  const timeMs = timestamp > 1e11 ? timestamp : timestamp * 1000;
  const elapsedSec = Math.max(0, Math.floor((now - timeMs) / 1000));

  if (elapsedSec < 10) return "just now";
  if (elapsedSec < 60) return `${elapsedSec}s ago`;
  const mins = Math.floor(elapsedSec / 60);
  if (mins < 60) return `${mins}m ago`;
  const hours = Math.floor(mins / 60);
  if (hours < 24) return `${hours}h ago`;
  return `${Math.floor(hours / 24)}d ago`;
}

export default function AlertRow({ alert, onRemediated }) {
  const [expanded, setExpanded] = useState(false);
  const [relativeTime, setRelativeTime] = useState(() => formatRelativeTime(alert.timestamp || alert.last_seen));

  useEffect(() => {
    const update = () => setRelativeTime(formatRelativeTime(alert.timestamp || alert.last_seen));
    const timer = setInterval(update, 5000);
    return () => clearInterval(timer);
  }, [alert.timestamp, alert.last_seen]);

  const severityKey = alert.severity || "LOW";
  const config = severityConfig[severityKey] || severityConfig.LOW;
  const SeverityIcon = config.icon;
  const isCritical = severityKey === "CRITICAL";

  return (
    <motion.div
      layout
      initial={{ opacity: 0, y: -12 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, scale: 0.98 }}
      transition={{ duration: 0.3 }}
      className={`rounded-2xl border ${config.border} bg-[#0d1527] overflow-hidden transition-all shadow-md group ${
        isCritical ? 'shadow-rose-950/30' : ''
      }`}
    >
      <div
        onClick={() => setExpanded(!expanded)}
        className="flex items-center justify-between p-4 cursor-pointer hover:bg-slate-800/30 transition-colors gap-4 select-none"
        role="button"
        tabIndex={0}
        onKeyDown={(e) => { if (e.key === 'Enter' || e.key === ' ') setExpanded(!expanded); }}
        aria-expanded={expanded}
      >
        <div className={`w-1.5 self-stretch rounded-full ${config.bar}`} />

        <div className={`flex items-center gap-1.5 px-2.5 py-1 rounded-lg text-xs font-bold uppercase ${config.bg} ${config.color} border ${config.border} shrink-0`}>
          <SeverityIcon className="w-3.5 h-3.5" />
          <span>{config.label}</span>
        </div>

        <div className="flex-1 min-w-0 flex items-center gap-2 flex-wrap">
          {(alert.signals && alert.signals.length > 0 ? alert.signals : ["ANOMALY"]).map((sig) => (
            <span
              key={sig}
              className="text-[11px] font-mono font-medium px-2 py-0.5 rounded bg-slate-800/80 text-slate-300 border border-slate-700/60 shrink-0"
            >
              {sig}
            </span>
          ))}

          {alert.event_count > 1 && (
            <span className="text-[10px] font-mono px-2 py-0.5 rounded-full bg-sky-500/20 text-sky-300 border border-sky-500/40 font-bold shrink-0">
              x{alert.event_count}
            </span>
          )}
        </div>

        <div className="hidden sm:flex flex-col items-start min-w-[130px]">
          <span className="text-xs font-mono font-bold text-white tracking-tight">{alert.ip}</span>
          <span className="text-[11px] text-slate-400 truncate max-w-[120px]">{alert.user || "unknown"}</span>
        </div>

        <div className="hidden md:flex items-center gap-1.5 text-xs text-slate-300 shrink-0 min-w-[110px]">
          <span className="text-base leading-none">{alert.flag || "🌐"}</span>
          <span className="truncate max-w-[90px]">{alert.country || "Unknown"}</span>
        </div>

        <div className="text-xs text-slate-400 font-mono shrink-0 min-w-[70px] text-right">
          {relativeTime}
        </div>

        <div className="flex items-center gap-2 shrink-0">
          <div className="flex flex-col items-end">
            <span className="text-[10px] uppercase font-bold text-slate-500">Risk</span>
            <span className={`text-sm font-mono font-extrabold ${config.color}`}>
              {alert.risk_score || 0}
            </span>
          </div>

          <motion.div
            animate={{ rotate: expanded ? 180 : 0 }}
            transition={{ duration: 0.2 }}
            className="p-1 rounded-full text-slate-400 group-hover:text-white"
          >
            <ChevronDown className="w-4 h-4" />
          </motion.div>
        </div>
      </div>

      <AnimatePresence>
        {expanded && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: "auto", opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            transition={{ duration: 0.3, ease: "easeInOut" }}
            className="overflow-hidden"
          >
            <AlertDetail alert={alert} onRemediated={onRemediated} />
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  );
}
