import React, { useEffect, useState } from "react";
import { motion, useReducedMotion, animate } from "framer-motion";

export default function RiskMeter({ score = 0, size = 80 }) {
  const reducedMotion = useReducedMotion();
  const [displayScore, setDisplayScore] = useState(0);

  const getBandInfo = (val) => {
    if (val >= 70) {
      return {
        color: "#f43f5e",
        text: "text-rose-400",
        label: "CRITICAL",
        glow: "drop-shadow(0 0 10px rgba(244, 63, 94, 0.6))"
      };
    }
    if (val >= 40) {
      return {
        color: "#f97316",
        text: "text-orange-400",
        label: "HIGH",
        glow: "drop-shadow(0 0 8px rgba(249, 115, 22, 0.4))"
      };
    }
    if (val >= 20) {
      return {
        color: "#f59e0b",
        text: "text-amber-400",
        label: "MEDIUM",
        glow: "drop-shadow(0 0 6px rgba(245, 158, 11, 0.3))"
      };
    }
    return {
      color: "#10b981",
      text: "text-emerald-400",
      label: "LOW",
      glow: "drop-shadow(0 0 6px rgba(16, 185, 129, 0.3))"
    };
  };

  const clampedScore = Math.max(0, Math.min(100, Math.round(score)));
  const band = getBandInfo(clampedScore);

  useEffect(() => {
    if (reducedMotion) return;
    const controls = animate(0, clampedScore, {
      duration: 0.6,
      ease: "easeOut",
      onUpdate: (latest) => setDisplayScore(Math.round(latest))
    });
    return () => controls.stop();
  }, [clampedScore, reducedMotion]);

  const radius = size * 0.38;
  const circumference = 2 * Math.PI * radius;
  const strokeDashoffset = circumference - (clampedScore / 100) * circumference;
  const thresholds = [20, 40, 70];

  const finalValue = reducedMotion ? clampedScore : displayScore;

  return (
    <div
      className="relative flex items-center justify-center"
      style={{ width: size, height: size }}
      role="progressbar"
      aria-valuenow={clampedScore}
      aria-valuemin={0}
      aria-valuemax={100}
      aria-label={`Risk score ${clampedScore} (${band.label})`}
    >
      <svg
        width={size}
        height={size}
        className={`transform -rotate-90 overflow-visible ${clampedScore >= 70 && !reducedMotion ? 'animate-pulse' : ''}`}
        style={{ filter: band.glow }}
      >
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          stroke="#1e293b"
          strokeWidth={size * 0.08}
          fill="transparent"
        />

        <motion.circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          stroke={band.color}
          strokeWidth={size * 0.08}
          fill="transparent"
          strokeDasharray={circumference}
          strokeDashoffset={strokeDashoffset}
          strokeLinecap="round"
          initial={reducedMotion ? false : { strokeDashoffset: circumference }}
          animate={{ strokeDashoffset }}
          transition={{ duration: 0.8, ease: "easeOut" }}
        />

        {thresholds.map((th) => {
          const angle = (th / 100) * 360;
          const rad = (angle * Math.PI) / 180;
          const x1 = size / 2 + (radius - 4) * Math.cos(rad);
          const y1 = size / 2 + (radius - 4) * Math.sin(rad);
          const x2 = size / 2 + (radius + 4) * Math.cos(rad);
          const y2 = size / 2 + (radius + 4) * Math.sin(rad);
          return (
            <line
              key={th}
              x1={x1}
              y1={y1}
              x2={x2}
              y2={y2}
              stroke="#64748b"
              strokeWidth="1.5"
            />
          );
        })}
      </svg>

      <div className="absolute flex flex-col items-center justify-center text-center">
        <span className={`font-mono font-bold leading-none ${band.text}`} style={{ fontSize: size * 0.28 }}>
          {finalValue}
        </span>
        <span className="text-[9px] uppercase font-bold tracking-widest text-slate-400 mt-0.5">
          {band.label}
        </span>
      </div>
    </div>
  );
}
