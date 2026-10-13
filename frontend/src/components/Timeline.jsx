import React from "react";
import { motion } from "framer-motion";
import { Clock } from "lucide-react";

export default function Timeline({ alerts = [] }) {
  const events = alerts.slice(0, 8).map((a) => {
    const timeVal = a.timestamp || a.last_seen;
    const timeMs = timeVal ? (timeVal > 1e11 ? timeVal : timeVal * 1000) : 0;
    return {
      id: a._id || `${a.ip}-${timeVal || "event"}`,
      type: a.severity === "CRITICAL" ? "critical" : a.severity === "HIGH" ? "warning" : "info",
      message: `${a.signals?.join(", ") || "Suspicious Activity"} from ${a.ip}`,
      time: timeMs ? new Date(timeMs).toLocaleTimeString() : "--:--:--",
      user: a.user || "unknown"
    };
  });

  return (
    <div className="bg-[#0d1527] border border-slate-800 rounded-2xl p-5 shadow-lg h-full">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-2">
          <Clock className="w-4 h-4 text-sky-400" />
          <h3 className="text-sm font-bold text-white">Event Log Timeline</h3>
        </div>
        <span className="text-[11px] font-mono text-slate-500">{events.length} Recent</span>
      </div>

      {events.length === 0 ? (
        <div className="py-8 text-center text-slate-500 text-xs">No recent events recorded.</div>
      ) : (
        <div className="space-y-4 relative before:absolute before:left-2 before:top-2 before:bottom-2 before:w-[2px] before:bg-slate-800">
          {events.map((event, index) => (
            <motion.div
              key={event.id}
              initial={{ opacity: 0, x: -10 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: index * 0.05 }}
              className="relative pl-7"
            >
              <div
                className={`absolute left-0.5 top-1.5 w-3.5 h-3.5 rounded-full border-2 border-[#0d1527] ${
                  event.type === "critical"
                    ? "bg-rose-500"
                    : event.type === "warning"
                    ? "bg-orange-500"
                    : "bg-sky-500"
                }`}
              />

              <div className="bg-slate-900/60 p-2.5 rounded-xl border border-slate-800/80 text-xs">
                <div className="flex items-center justify-between text-slate-300 font-medium">
                  <span className="font-mono text-[11px] truncate">{event.message}</span>
                  <span className="text-slate-500 text-[10px] font-mono ml-2 shrink-0">{event.time}</span>
                </div>
                <div className="text-[10px] text-slate-500 mt-0.5">Account: {event.user}</div>
              </div>
            </motion.div>
          ))}
        </div>
      )}
    </div>
  );
}
