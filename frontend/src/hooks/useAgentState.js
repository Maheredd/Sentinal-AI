import { useState, useEffect } from "react";

/**
 * Derives agent state machine (idle, scanning, analyzing, responding)
 * based on live SSE stream activity and latest alert metadata.
 */
export function useAgentState(latestAlert, activeThreatsCount = 0) {
  const [state, setState] = useState(() => (activeThreatsCount > 0 ? "scanning" : "idle"));
  const [statusMessage, setStatusMessage] = useState("Agent active. Continuous cloud surveillance running.");

  useEffect(() => {
    let t1, t2, t3;

    if (!latestAlert) {
      const timer = setTimeout(() => {
        if (activeThreatsCount > 0) {
          setState("scanning");
          setStatusMessage(`Continuous cloud inspection. Monitoring ${activeThreatsCount} active threat indicators.`);
        } else {
          setState("idle");
          setStatusMessage("Agent standing by. Continuous cloud surveillance running.");
        }
      }, 0);
      return () => clearTimeout(timer);
    }

    const ip = latestAlert.ip || "target host";
    const signals = latestAlert.signals || [];
    const count = latestAlert.event_count || 1;

    // Transition into analysis phase
    const t0 = setTimeout(() => {
      setState("analyzing");
      setStatusMessage(`Correlating ${count} events from ${ip}...`);
    }, 0);

    t1 = setTimeout(() => {
      setState("analyzing");
      setStatusMessage(`Scoring ML anomaly & validating ${signals.join(", ") || "behavior"}...`);
    }, 1500);

    t2 = setTimeout(() => {
      setState("responding");
      setStatusMessage(`Applying playbook policies for ${ip}...`);
    }, 3000);

    t3 = setTimeout(() => {
      setState(activeThreatsCount > 0 ? "scanning" : "idle");
      setStatusMessage("Protection active. Surveillance sustained.");
    }, 5500);

    return () => {
      clearTimeout(t0);
      clearTimeout(t1);
      clearTimeout(t2);
      clearTimeout(t3);
    };
  }, [latestAlert, activeThreatsCount]);

  return { state, statusMessage };
}
