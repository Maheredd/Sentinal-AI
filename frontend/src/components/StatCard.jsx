import React, { useEffect, useState } from "react";
import { motion, useReducedMotion, animate } from "framer-motion";
import { Activity, ShieldAlert, AlertOctagon, Server, TrendingUp, TrendingDown } from "lucide-react";

const STAT_STYLES = {
  blue: {
    icon: Activity,
    bg: "bg-sky-500/10",
    border: "border-sky-500/20",
    text: "text-sky-400",
    glow: "rgba(56, 189, 248, 0.15)",
    sparkline: "#38bdf8"
  },
  amber: {
    icon: ShieldAlert,
    bg: "bg-amber-500/10",
    border: "border-amber-500/20",
    text: "text-amber-400",
    glow: "rgba(245, 158, 11, 0.15)",
    sparkline: "#f59e0b"
  },
  rose: {
    icon: AlertOctagon,
    bg: "bg-rose-500/10",
    border: "border-rose-500/20",
    text: "text-rose-400",
    glow: "rgba(244, 63, 94, 0.15)",
    sparkline: "#f43f5e"
  },
  emerald: {
    icon: Server,
    bg: "bg-emerald-500/10",
    border: "border-emerald-500/20",
    text: "text-emerald-400",
    glow: "rgba(16, 185, 129, 0.15)",
    sparkline: "#10b981"
  }
};

export default function StatCard({ title, value = 0, variant = "blue", delta = 0, history = [] }) {
  const reducedMotion = useReducedMotion();
  const [displayValue, setDisplayValue] = useState(0);
  const style = STAT_STYLES[variant] || STAT_STYLES.blue;
  const Icon = style.icon;

  useEffect(() => {
    if (reducedMotion || typeof value !== "number") return;
    const controls = animate(0, value, {
      duration: 0.6,
      ease: "easeOut",
      onUpdate: (latest) => setDisplayValue(Math.round(latest))
    });
    return () => controls.stop();
  }, [value, reducedMotion]);

  const sparkPoints = history.length > 0 ? history.slice(-30) : [0, 0, 0, 0, 0];
  const minVal = Math.min(...sparkPoints, 0);
  const maxVal = Math.max(...sparkPoints, 1);
  const range = maxVal - minVal || 1;

  const width = 120;
  const height = 32;
  const step = sparkPoints.length > 1 ? width / (sparkPoints.length - 1) : width;
  const pathD = sparkPoints.map((pt, idx) => {
    const x = idx * step;
    const y = height - ((pt - minVal) / range) * (height - 6) - 3;
    return `${idx === 0 ? "M" : "L"} ${x.toFixed(1)} ${y.toFixed(1)}`;
  }).join(" ");

  const formattedDisplay = reducedMotion
    ? (typeof value === "number" ? value.toLocaleString() : value)
    : (typeof value === "number" ? displayValue.toLocaleString() : value);

  return (
    <motion.div
      whileHover={reducedMotion ? {} : { y: -3, transition: { duration: 0.2 } }}
      className={`relative overflow-hidden rounded-2xl bg-[#0d1527] border ${style.border} p-5 shadow-lg flex flex-col justify-between`}
      style={{
        boxShadow: `0 4px 20px -2px ${style.glow}`
      }}
    >
      <div className="flex items-start justify-between mb-3">
        <div className={`p-2.5 rounded-xl ${style.bg} border ${style.border} ${style.text}`}>
          <Icon className="w-5 h-5" />
        </div>

        {delta !== 0 && (
          <div className={`flex items-center gap-1 text-xs font-semibold px-2 py-0.5 rounded-full ${delta > 0 ? 'bg-rose-500/10 text-rose-400 border border-rose-500/20' : 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20'}`}>
            {delta > 0 ? <TrendingUp className="w-3 h-3" /> : <TrendingDown className="w-3 h-3" />}
            <span>{Math.abs(delta)}%</span>
          </div>
        )}
      </div>

      <div>
        <h3 className="text-xs font-medium text-slate-400 tracking-wider uppercase mb-1">{title}</h3>
        <div className="flex items-baseline justify-between">
          <div className="text-3xl font-extrabold text-white font-mono tracking-tight">
            {formattedDisplay}
          </div>

          <div className="w-[120px] h-8 flex items-center">
            <svg width={width} height={height} className="overflow-visible">
              <path
                d={pathD}
                fill="none"
                stroke={style.sparkline}
                strokeWidth="2"
                strokeLinecap="round"
                strokeLinejoin="round"
                className="opacity-80"
              />
            </svg>
          </div>
        </div>
      </div>
    </motion.div>
  );
}
