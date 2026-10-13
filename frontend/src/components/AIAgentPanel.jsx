import React, { useEffect, useState } from "react";
import { motion, useReducedMotion } from "framer-motion";
import { BrainCircuit, ShieldAlert, CheckCircle, Zap } from "lucide-react";
import { useAgentState } from "../hooks/useAgentState";

export default function AIAgentPanel({ latestAlert, activeThreatsCount = 0 }) {
  const reducedMotion = useReducedMotion();
  const [isVisible, setIsVisible] = useState(true);
  const { state, statusMessage } = useAgentState(latestAlert, activeThreatsCount);

  useEffect(() => {
    const handleVis = () => setIsVisible(!document.hidden);
    document.addEventListener("visibilitychange", handleVis);
    return () => document.removeEventListener("visibilitychange", handleVis);
  }, []);

  // Compute ring rotation duration and visual styling based on threat intensity
  const isHighThreat = activeThreatsCount > 0 || state === "analyzing" || state === "responding";
  const ringSpeed = state === "analyzing" ? 3 : state === "responding" ? 4 : isHighThreat ? 6 : 12;

  const stateColors = {
    idle: {
      accent: "text-sky-400",
      border: "border-sky-500/30",
      bg: "bg-sky-500/10",
      glow: "rgba(56, 189, 248, 0.2)",
      indicator: "bg-sky-400"
    },
    scanning: {
      accent: "text-emerald-400",
      border: "border-emerald-500/30",
      bg: "bg-emerald-500/10",
      glow: "rgba(16, 185, 129, 0.2)",
      indicator: "bg-emerald-400"
    },
    analyzing: {
      accent: "text-amber-400",
      border: "border-amber-500/30",
      bg: "bg-amber-500/10",
      glow: "rgba(245, 158, 11, 0.3)",
      indicator: "bg-amber-400"
    },
    responding: {
      accent: "text-rose-400",
      border: "border-rose-500/30",
      bg: "bg-rose-500/10",
      glow: "rgba(244, 63, 94, 0.4)",
      indicator: "bg-rose-400"
    }
  };

  const currentTheme = stateColors[state] || stateColors.idle;

  return (
    <div
      className={`rounded-2xl border ${currentTheme.border} bg-[#0d1527] p-6 relative overflow-hidden flex flex-col items-center justify-center text-center shadow-lg transition-colors duration-500`}
      style={{ boxShadow: `0 4px 30px -4px ${currentTheme.glow}` }}
    >
      {/* Dynamic ambient backdrop aura */}
      <div
        className="absolute inset-0 pointer-events-none transition-colors duration-700"
        style={{
          background: `radial-gradient(circle at center, ${currentTheme.glow} 0%, transparent 70%)`
        }}
      />

      {/* AI Visual Core */}
      <div className="relative w-44 h-44 mb-4 flex items-center justify-center">
        {/* Outer Rotating Dashed Ring */}
        {!reducedMotion && isVisible ? (
          <motion.div
            animate={{ rotate: 360 }}
            transition={{ duration: ringSpeed, repeat: Infinity, ease: "linear" }}
            className={`absolute inset-0 border border-dashed ${currentTheme.border} rounded-full`}
          />
        ) : (
          <div className={`absolute inset-0 border border-dashed ${currentTheme.border} rounded-full`} />
        )}

        {/* Counter-rotating Inner Ring */}
        {!reducedMotion && isVisible ? (
          <motion.div
            animate={{ rotate: -360 }}
            transition={{ duration: ringSpeed * 1.5, repeat: Infinity, ease: "linear" }}
            className="absolute inset-3 border border-slate-700/60 rounded-full"
          />
        ) : (
          <div className="absolute inset-3 border border-slate-700/60 rounded-full" />
        )}

        {/* Pulsing Core */}
        <motion.div
          animate={!reducedMotion && isVisible ? { scale: [1, 1.06, 1], opacity: [0.8, 1, 0.8] } : {}}
          transition={{ duration: 2, repeat: Infinity, ease: "easeInOut" }}
          className={`w-20 h-20 rounded-full ${currentTheme.bg} border ${currentTheme.border} flex items-center justify-center backdrop-blur-md shadow-inner`}
        >
          {state === "responding" ? (
            <Zap className={`w-9 h-9 ${currentTheme.accent}`} />
          ) : isHighThreat ? (
            <ShieldAlert className={`w-9 h-9 ${currentTheme.accent}`} />
          ) : (
            <BrainCircuit className={`w-9 h-9 ${currentTheme.accent}`} />
          )}
        </motion.div>
      </div>

      {/* State & Dynamic Status Line */}
      <div className="relative z-10 space-y-2 max-w-[280px]">
        <div className="flex items-center justify-center gap-2">
          <span className={`w-2 h-2 rounded-full ${currentTheme.indicator} ${!reducedMotion ? 'animate-pulse' : ''}`} />
          <h3 className={`text-xs font-mono font-bold tracking-widest uppercase ${currentTheme.accent}`}>
            Autonomous Agent • {state}
          </h3>
        </div>

        <p className="text-slate-300 text-xs font-medium leading-relaxed min-h-[36px] flex items-center justify-center">
          {statusMessage}
        </p>
      </div>
    </div>
  );
}
