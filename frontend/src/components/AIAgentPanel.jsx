import React from 'react';
import { motion } from 'framer-motion';
import { BrainCircuit, Scan, ShieldCheck, Activity } from 'lucide-react';
// import Lottie from 'lottie-react';
// import aiAnimation from '../assets/ai-scan.json'; // Placeholder for Lottie

const AIAgentPanel = () => {
    return (
        <div className="bg-slate-900/50 backdrop-blur-xl border border-indigo-500/30 rounded-2xl p-6 relative overflow-hidden group min-h-[300px] flex flex-col items-center justify-center">
            {/* Background Glow Effect */}
            <div className="absolute inset-0 bg-indigo-500/5 blur-[100px] group-hover:bg-indigo-500/10 transition-all duration-700" />

            {/* AI Visual Core */}
            <div className="relative z-10 w-48 h-48 mb-6 flex items-center justify-center">
                {/* Rotating Rings */}
                <motion.div
                    animate={{ rotate: 360 }}
                    transition={{ duration: 10, repeat: Infinity, ease: "linear" }}
                    className="absolute inset-0 border border-dashed border-indigo-500/30 rounded-full"
                />
                <motion.div
                    animate={{ rotate: -360 }}
                    transition={{ duration: 15, repeat: Infinity, ease: "linear" }}
                    className="absolute inset-4 border border-indigo-400/20 rounded-full"
                />

                {/* Pulsing Core */}
                <motion.div
                    animate={{ scale: [1, 1.1, 1], opacity: [0.5, 1, 0.5] }}
                    transition={{ duration: 2, repeat: Infinity }}
                    className="w-24 h-24 bg-indigo-600/20 rounded-full backdrop-blur-md flex items-center justify-center border border-indigo-500/50 shadow-[0_0_30px_rgba(79,70,229,0.3)]"
                >
                    <BrainCircuit className="w-10 h-10 text-indigo-400" />
                </motion.div>

                {/* Scanning Beam */}
                <motion.div
                    animate={{ rotate: 360 }}
                    transition={{ duration: 4, repeat: Infinity, ease: "linear" }}
                    className="absolute inset-0 rounded-full bg-gradient-to-t from-transparent via-transparent to-indigo-500/10"
                    style={{ maskImage: 'linear-gradient(to bottom, transparent, black)' }}
                />
            </div>

            {/* Status Text with Typing Effect */}
            <div className="relative z-10 text-center space-y-2">
                <div className="flex items-center gap-2 justify-center">
                    <span className="w-2 h-2 bg-emerald-500 rounded-full animate-pulse" shadow-emerald="true" />
                    <h3 className="text-emerald-400 font-mono text-sm tracking-widest uppercase">Sentinel AI Active</h3>
                </div>
                <p className="text-slate-400 text-xs font-medium max-w-[200px] mx-auto leading-relaxed">
                    Analyzing cloud access logs for anomaly patterns...
                </p>
            </div>

            {/* Decorative Corners */}
            <div className="absolute top-4 left-4 w-2 h-2 border-t border-l border-indigo-500/50" />
            <div className="absolute top-4 right-4 w-2 h-2 border-t border-r border-indigo-500/50" />
            <div className="absolute bottom-4 left-4 w-2 h-2 border-b border-l border-indigo-500/50" />
            <div className="absolute bottom-4 right-4 w-2 h-2 border-b border-r border-indigo-500/50" />
        </div>
    );
};

export default AIAgentPanel;
