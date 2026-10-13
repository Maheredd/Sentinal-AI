import React, { useState } from "react";
import { motion } from "framer-motion";
import { Sparkles, ShieldCheck, Loader2, CheckCircle } from "lucide-react";
import { executeHealing } from "../api";

export default function ExplainableAI({ explanation, factors = [], alertId }) {
  const [executing, setExecuting] = useState(false);
  const [executed, setExecuted] = useState(false);

  const handleExecute = async () => {
    if (!alertId || executed) return;
    setExecuting(true);
    try {
      const res = await executeHealing(alertId);
      if (res && res.status === "SUCCESS") {
        setExecuted(true);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setExecuting(false);
    }
  };

  return (
    <div className="bg-[#0f172a] border border-sky-500/20 rounded-2xl overflow-hidden shadow-lg p-5 space-y-4">
      <div className="flex items-center gap-2 text-sky-400 font-bold text-sm">
        <Sparkles className="w-4 h-4" />
        <h4>XAI Root Cause Analysis</h4>
      </div>

      <div className="text-slate-300 text-sm leading-relaxed whitespace-pre-wrap">
        {explanation || "Anomalous patterns detected across parameters and baseline telemetry."}
      </div>

      <div className="space-y-1.5">
        <div className="text-[10px] text-slate-500 uppercase font-bold tracking-wider">Contributing Factors</div>
        <div className="flex flex-wrap gap-2">
          {factors.map((factor, i) => (
            <span
              key={i}
              className="text-xs bg-sky-500/10 text-sky-300 border border-sky-500/20 px-2.5 py-1 rounded-lg font-medium"
            >
              {factor}
            </span>
          ))}
        </div>
      </div>

      <div className="pt-3 border-t border-slate-800 flex items-center justify-between">
        <div className="flex items-center gap-2.5">
          <div className={`p-2 rounded-xl ${executed ? "bg-indigo-500/10 text-indigo-400" : "bg-emerald-500/10 text-emerald-400"}`}>
            {executed ? <CheckCircle className="w-4 h-4" /> : <ShieldCheck className="w-4 h-4" />}
          </div>
          <div>
            <div className="text-xs text-slate-400">Playbook State</div>
            <div className="text-xs font-bold text-white">
              {executed ? "Remediation Executed" : "Ready for Execution"}
            </div>
          </div>
        </div>

        <motion.button
          whileHover={!executed ? { scale: 1.02 } : {}}
          whileTap={!executed ? { scale: 0.98 } : {}}
          onClick={handleExecute}
          disabled={executing || executed || !alertId}
          className={`px-4 py-2 rounded-xl font-bold text-xs uppercase tracking-wider flex items-center gap-1.5 transition-all ${
            executed
              ? "bg-slate-800 text-slate-500 cursor-not-allowed"
              : executing
              ? "bg-sky-600/50 text-white cursor-wait"
              : "bg-sky-600 hover:bg-sky-500 text-white shadow-lg shadow-sky-600/20"
          }`}
        >
          {executing && <Loader2 className="w-3.5 h-3.5 animate-spin" />}
          {executed ? "Executed" : executing ? "Executing..." : "Execute"}
        </motion.button>
      </div>
    </div>
  );
}
