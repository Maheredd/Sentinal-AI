import React from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Sparkles, ArrowRight, ShieldCheck, Search } from 'lucide-react';

const ExplainableAI = ({ explanation, factors = [] }) => {
    return (
        <div className="bg-gradient-to-br from-indigo-950/30 to-slate-900/50 backdrop-blur-md border border-indigo-500/20 rounded-xl overflow-hidden">
            <div className="p-4 border-b border-indigo-500/10 flex items-center gap-2">
                <Sparkles className="w-4 h-4 text-indigo-400" />
                <h4 className="text-indigo-200 font-bold text-sm">XAI Root Cause Analysis</h4>
            </div>

            <div className="p-4 space-y-4">
                <p className="text-slate-300 text-sm leading-relaxed">
                    {explanation || "AI has detected infinite loop patterns in request parameters combined with high-frequency access from a previously unknown IP address."}
                </p>

                <div className="space-y-2">
                    <p className="text-xs text-slate-500 uppercase font-semibold">Contributing Factors</p>
                    <div className="flex flex-wrap gap-2">
                        {factors.length > 0 ? factors.map((factor, i) => (
                            <span key={i} className="text-xs bg-indigo-500/10 text-indigo-300 border border-indigo-500/20 px-2 py-1 rounded-md">
                                {factor}
                            </span>
                        )) : (
                            <>
                                <span className="text-xs bg-indigo-500/10 text-indigo-300 border border-indigo-500/20 px-2 py-1 rounded-md">Abnormal IP</span>
                                <span className="text-xs bg-indigo-500/10 text-indigo-300 border border-indigo-500/20 px-2 py-1 rounded-md">Rapid Requests</span>
                                <span className="text-xs bg-indigo-500/10 text-indigo-300 border border-indigo-500/20 px-2 py-1 rounded-md">SQL Keyword Match</span>
                            </>
                        )}
                    </div>
                </div>

                <div className="bg-slate-950/50 p-3 rounded-lg border border-slate-800 flex items-center gap-3">
                    <div className="p-2 bg-emerald-500/10 rounded-full">
                        <ShieldCheck className="w-4 h-4 text-emerald-400" />
                    </div>
                    <div>
                        <p className="text-slate-400 text-xs">Recommended Action</p>
                        <p className="text-emerald-400 text-sm font-medium">Block IP & Reset Session</p>
                    </div>
                    <motion.button
                        whileHover={{ scale: 1.05 }}
                        whileTap={{ scale: 0.95 }}
                        className="ml-auto bg-emerald-600 hover:bg-emerald-500 text-white text-xs px-3 py-1.5 rounded-lg font-medium transition-colors shadow-lg shadow-emerald-500/20"
                    >
                        Execute
                    </motion.button>
                </div>
            </div>
        </div>
    );
};

export default ExplainableAI;
