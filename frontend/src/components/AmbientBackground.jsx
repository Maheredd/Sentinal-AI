import React, { useEffect, useState } from "react";
import { motion, useReducedMotion } from "framer-motion";

export default function AmbientBackground({ threatLevel = 0 }) {
  const reducedMotion = useReducedMotion();
  const [isDocumentVisible, setIsDocumentVisible] = useState(true);

  useEffect(() => {
    const handleVisibility = () => {
      setIsDocumentVisible(!document.hidden);
    };
    document.addEventListener("visibilitychange", handleVisibility);
    return () => document.removeEventListener("visibilitychange", handleVisibility);
  }, []);

  // Clamped 0-100 threat score drives the tint shift from cool cyan/blue to alert crimson
  const normalizedThreat = Math.min(100, Math.max(0, threatLevel));
  const redRatio = normalizedThreat / 100;

  // Blue hue (210) to Red hue (0)
  const glowColorPrimary = `hsla(${210 - redRatio * 200}, 85%, 55%, ${0.08 + redRatio * 0.12})`;
  const glowColorSecondary = `hsla(${230 - redRatio * 210}, 80%, 50%, ${0.06 + redRatio * 0.1})`;

  return (
    <div className="fixed inset-0 pointer-events-none z-0 overflow-hidden" aria-hidden="true">
      {/* Dynamic radial glow that shifts from blue toward red with threat level */}
      <div
        className="absolute -top-40 -left-40 w-[600px] h-[600px] rounded-full transition-colors duration-1000"
        style={{
          background: `radial-gradient(circle, ${glowColorPrimary} 0%, transparent 70%)`
        }}
      />
      <div
        className="absolute -bottom-40 -right-40 w-[700px] h-[700px] rounded-full transition-colors duration-1000"
        style={{
          background: `radial-gradient(circle, ${glowColorSecondary} 0%, transparent 70%)`
        }}
      />

      {/* Faint animated grid with slow drift */}
      {!reducedMotion && isDocumentVisible ? (
        <motion.div
          animate={{ x: [-20, 0, -20], y: [-20, 0, -20] }}
          transition={{ duration: 40, repeat: Infinity, ease: "linear" }}
          className="absolute -inset-10 opacity-[0.03]"
          style={{
            backgroundImage: `linear-gradient(to right, #ffffff 1px, transparent 1px), linear-gradient(to bottom, #ffffff 1px, transparent 1px)`,
            backgroundSize: "40px 40px"
          }}
        />
      ) : (
        <div
          className="absolute inset-0 opacity-[0.03]"
          style={{
            backgroundImage: `linear-gradient(to right, #ffffff 1px, transparent 1px), linear-gradient(to bottom, #ffffff 1px, transparent 1px)`,
            backgroundSize: "40px 40px"
          }}
        />
      )}
    </div>
  );
}
