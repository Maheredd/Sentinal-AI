import React, { useState, useEffect, useRef } from "react";
import { Terminal, Pause, Play } from "lucide-react";

export default function LogStream({ logs = [] }) {
  const [isHovered, setIsHovered] = useState(false);
  const scrollRef = useRef(null);

  // Auto-scroll when new log arrives, paused when user hovers
  useEffect(() => {
    if (!isHovered && scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [logs, isHovered]);

  const getEventBadge = (event = "") => {
    const ev = event.toUpperCase();
    if (ev.includes("FAILED") || ev.includes("ERROR")) {
      return "text-rose-400 bg-rose-500/10 border-rose-500/20";
    }
    if (ev.includes("WARN") || ev.includes("ABUSE")) {
      return "text-amber-400 bg-amber-500/10 border-amber-500/20";
    }
    if (ev.includes("SUCCESS") || ev.includes("LOGIN")) {
      return "text-emerald-400 bg-emerald-500/10 border-emerald-500/20";
    }
    return "text-sky-400 bg-sky-500/10 border-sky-500/20";
  };

  return (
    <div
      className="bg-[#0b1220] border border-slate-800 rounded-2xl p-4 flex flex-col h-[320px] shadow-lg relative overflow-hidden"
      onMouseEnter={() => setIsHovered(true)}
      onMouseLeave={() => setIsHovered(false)}
    >
      {/* Header */}
      <div className="flex items-center justify-between pb-3 border-b border-slate-800/80 mb-2">
        <div className="flex items-center gap-2">
          <Terminal className="w-4 h-4 text-sky-400" />
          <h3 className="text-xs font-bold text-slate-200 uppercase tracking-wider">Live Ingestion Telemetry</h3>
          <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse ml-1" />
        </div>

        <div className="flex items-center gap-2 text-[11px] text-slate-500 font-mono">
          {isHovered ? (
            <span className="flex items-center gap-1 text-amber-400">
              <Pause className="w-3 h-3" /> Auto-scroll paused
            </span>
          ) : (
            <span className="flex items-center gap-1 text-slate-500">
              <Play className="w-3 h-3" /> Streaming live ({logs.length}/200)
            </span>
          )}
        </div>
      </div>

      {/* Log lines container */}
      <div
        ref={scrollRef}
        className="flex-1 overflow-y-auto space-y-1.5 font-mono text-[11px] pr-2 scroll-smooth"
      >
        {logs.length === 0 ? (
          <div className="h-full flex items-center justify-center text-slate-600 text-xs italic">
            Waiting for live telemetry stream from cloud access gateway...
          </div>
        ) : (
          logs.map((item, idx) => {
            const isNewest = idx === logs.length - 1;
            const timeStr = item.timestamp
              ? new Date(item.timestamp > 1e11 ? item.timestamp : item.timestamp * 1000).toLocaleTimeString()
              : "Live";

            return (
              <div
                key={item.id || idx}
                className={`flex items-baseline gap-2 py-1 px-2 rounded-lg hover:bg-slate-800/40 transition-colors ${
                  isNewest ? 'border-l-2 border-sky-400 bg-sky-950/20' : ''
                }`}
              >
                <span className="text-slate-600 select-none shrink-0">[{timeStr}]</span>
                <span className={`px-1.5 py-0.2 rounded border text-[10px] font-bold shrink-0 ${getEventBadge(item.event)}`}>
                  {item.event || "LOG"}
                </span>
                <span className="text-slate-300 font-bold shrink-0">{item.ip}</span>
                <span className="text-slate-500 shrink-0">({item.user || "guest"})</span>
                <span className="text-slate-400 truncate flex-1">
                  {item.country && item.country !== "Unknown" ? `from ${item.country}` : ""}
                  {item.ml_score !== undefined ? ` • ML Anomaly: ${item.ml_score}` : ""}
                </span>
              </div>
            );
          })
        )}
      </div>
    </div>
  );
}
