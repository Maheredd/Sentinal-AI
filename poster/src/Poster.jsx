import React, { useEffect, useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Shield, Server, Activity, AlertOctagon, Zap, Layers, Network, Lock, Eye, CheckCircle, Database } from 'lucide-react';

const LOGS = [
  { level: "INFO", text: "Cloud Access Log ingestion started [Rate: 500/s]" },
  { level: "WARN", text: "Anomaly detected in API traffic (192.168.1.4)" },
  { level: "CRITICAL", text: "Isolation Forest flagged highly anomalous payload" },
  { level: "INFO", text: "Gemini AI investigating anomalous request..." },
  { level: "SUCCESS", text: "Self-healing triggered: IP blocklist updated" },
];

export default function Poster() {
  const [logIndex, setLogIndex] = useState(0);

  useEffect(() => {
    const int = setInterval(() => {
      setLogIndex((prev) => (prev + 1) % LOGS.length);
    }, 2500);
    return () => clearInterval(int);
  }, []);

  return (
    <div className="w-full h-screen bg-[#060c1c] text-slate-200 overflow-hidden font-sans relative flex items-center justify-center">
      {/* Background Effects */}
      <div className="absolute inset-0 z-0">
        <div className="absolute top-10 left-[-100px] w-[500px] h-[500px] bg-blue-600/10 rounded-full blur-[120px]"></div>
        <div className="absolute bottom-[-100px] right-20 w-[600px] h-[600px] bg-indigo-600/10 rounded-full blur-[120px]"></div>
        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-full h-[500px] bg-cyan-500/5 rounded-full blur-[150px]"></div>
      </div>
      
      {/* Grid Pattern */}
      <div 
        className="absolute inset-0 z-0 opacity-[0.03] pointer-events-none" 
        style={{ backgroundImage: 'linear-gradient(rgba(255,255,255,1) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,1) 1px, transparent 1px)', backgroundSize: '40px 40px' }}
      ></div>

      {/* Main Poster Container (16:9 Aspect Ratio Lock) */}
      <div className="relative z-10 w-full max-w-[1600px] aspect-[16/9] bg-slate-900/30 backdrop-blur-2xl border border-slate-700/50 rounded-3xl shadow-[0_0_50px_rgba(0,0,0,0.5)] flex flex-col p-10 overflow-hidden m-4">
        
        {/* Header */}
        <header className="flex justify-between items-center mb-10 w-full shrink-0">
          <div className="flex items-center gap-4">
            <motion.div 
              animate={{ rotate: 360 }}
              transition={{ duration: 10, ease: "linear", repeat: Infinity }}
              className="relative w-16 h-16 rounded-xl bg-blue-500/20 flex items-center justify-center border border-blue-500/30"
            >
              <Shield className="w-8 h-8 text-blue-400" />
              <div className="absolute inset-0 rounded-xl border border-blue-400/50 animate-ping opacity-20"></div>
            </motion.div>
            <div>
              <h1 className="text-5xl font-extrabold tracking-widest text-transparent bg-clip-text bg-gradient-to-r from-blue-400 to-cyan-300">
                SENTINEL-AI
              </h1>
              <p className="text-lg text-slate-400 font-mono mt-1 tracking-wide">
                [ AI-Driven Cloud Security Monitoring System ]
              </p>
            </div>
          </div>
          <div className="flex items-center gap-6 font-mono text-sm opacity-80 border border-slate-700/50 px-6 py-3 rounded-full bg-slate-800/50">
            <div className="flex items-center gap-2">
              <span className="w-3 h-3 rounded-full bg-emerald-500 animate-pulse"></span>
              <span className="text-emerald-400">System Online</span>
            </div>
            <div className="w-[1px] h-4 bg-slate-600"></div>
            <div className="flex items-center gap-2">
              <Activity className="w-4 h-4 text-cyan-500" />
              <span>Scanning: 12.4K Logs/s</span>
            </div>
          </div>
        </header>

        {/* Dynamic Content Grid */}
        <div className="grid grid-cols-12 grid-rows-2 gap-6 flex-1 h-full min-h-0">
          
          {/* Section 1: Real-Time Stream (Left Large) */}
          <motion.div 
            initial={{ opacity: 0, y: 30 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 }}
            className="col-span-5 row-span-2 bg-gradient-to-b from-slate-800/40 to-[#0b1120] border-l-4 border-blue-500 rounded-2xl p-8 flex flex-col justify-between relative overflow-hidden group"
          >
            <div className="absolute top-0 right-0 w-64 h-64 bg-blue-500/5 rounded-full blur-[80px] group-hover:bg-blue-500/10 transition-colors"></div>
            <div>
              <div className="flex items-center gap-3 mb-6">
                <Server className="w-6 h-6 text-blue-400" />
                <h2 className="text-2xl font-bold">Real-Time Processing</h2>
              </div>
              <p className="text-slate-400 text-lg leading-relaxed mb-6">
                Continuous ingestion of FastApi logs, cloud metrics, and access data. Zero latency between detection and auto-remediation.
              </p>
              
              <div className="bg-[#040813] border border-slate-700/50 rounded-xl p-4 font-mono text-sm space-y-3 relative overflow-hidden h-[240px]">
                <div className="absolute inset-0 bg-gradient-to-b from-transparent via-transparent to-[#040813] z-10 pointer-events-none"></div>
                <AnimatePresence mode="popLayout">
                  {LOGS.slice(0, logIndex + 1).map((log, i) => (
                    <motion.div 
                      key={i}
                      initial={{ opacity: 0, x: -20 }}
                      animate={{ opacity: 1, x: 0 }}
                      className="flex items-start gap-3 border-b border-slate-900/50 pb-2"
                    >
                      <span className="text-slate-600">[{new Date().toLocaleTimeString()}]</span>
                      <span className={`font-bold ${
                        log.level === 'CRITICAL' ? 'text-rose-500' :
                        log.level === 'WARN' ? 'text-amber-500' :
                        log.level === 'SUCCESS' ? 'text-emerald-500' : 'text-blue-400'
                      }`}>{log.level}</span>
                      <span className="text-slate-300">{log.text}</span>
                    </motion.div>
                  )).reverse()}
                </AnimatePresence>
                <motion.div 
                  animate={{ opacity: [0, 1, 0] }} transition={{ repeat: Infinity, duration: 1.5 }}
                  className="w-2 h-4 bg-emerald-500 mt-2 ml-1"
                ></motion.div>
              </div>
            </div>

            <div className="mt-8 pt-6 border-t border-slate-700/50 grid grid-cols-2 gap-4">
              <div className="bg-slate-800/30 p-4 rounded-xl">
                <div className="text-slate-500 text-sm mb-1">Architecture</div>
                <div className="text-lg font-bold text-white flex gap-2 items-center"><Database className="w-4 h-4 text-cyan-500"/> React + FastAPI</div>
              </div>
              <div className="bg-slate-800/30 p-4 rounded-xl">
                <div className="text-slate-500 text-sm mb-1">Data Layer</div>
                <div className="text-lg font-bold text-white flex gap-2 items-center"><Layers className="w-4 h-4 text-emerald-500"/> MongoDB Atlas</div>
              </div>
            </div>
          </motion.div>

          {/* Section 2: Hybrid Detection (Top Right) */}
          <motion.div 
            initial={{ opacity: 0, y: 30 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.2 }}
            className="col-span-7 row-span-1 bg-slate-800/30 border border-slate-700/50 rounded-2xl p-8 flex gap-8 items-center"
          >
            <div className="flex-1">
              <div className="flex items-center gap-3 mb-4">
                <AlertOctagon className="w-7 h-7 text-rose-400" />
                <h2 className="text-2xl font-bold">Hybrid Threat Detection</h2>
              </div>
              <p className="text-slate-400 text-lg mb-6">
                Combining deterministic rule-based logic with statistical Machine Learning for 99.9% accuracy.
              </p>
              <div className="flex gap-4">
                <div className="bg-amber-500/10 border border-amber-500/20 px-4 py-3 rounded-lg flex-1">
                  <div className="text-amber-400 font-bold mb-1">Rule-Based</div>
                  <div className="text-sm text-slate-300">SQLi, Brute Force, Impossible Travel</div>
                </div>
                <div className="bg-indigo-500/10 border border-indigo-500/20 px-4 py-3 rounded-lg flex-1">
                  <div className="text-indigo-400 font-bold mb-1">ML Anomaly (iForest)</div>
                  <div className="text-sm text-slate-300">Zero-Day Attacks, Behavioral Deviations</div>
                </div>
              </div>
            </div>
            
            <div className="w-48 h-48 relative shrink-0">
               <svg viewBox="0 0 100 100" className="w-full h-full text-blue-500/20 drop-shadow-[0_0_10px_rgba(59,130,246,0.5)]">
                 <circle cx="50" cy="50" r="45" fill="none" stroke="currentColor" strokeWidth="2" strokeDasharray="4 4" className="animate-[spin_20s_linear_infinite]" />
                 <circle cx="50" cy="50" r="30" fill="none" stroke="currentColor" strokeWidth="2" strokeDasharray="8 8" className="animate-[spin_15s_linear_infinite_reverse]" />
                 <motion.circle 
                    cx="50" cy="50" r="15" fill="currentColor" 
                    className="text-cyan-400"
                    animate={{ scale: [1, 1.2, 1] }} transition={{ repeat: Infinity, duration: 2 }}
                 />
               </svg>
            </div>
          </motion.div>

          {/* Section 3: Explainable AI & Healing (Bottom Right) */}
          <div className="col-span-7 row-span-1 grid grid-cols-2 gap-6">
            
            {/* Explainable AI */}
            <motion.div 
              initial={{ opacity: 0, y: 30 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.3 }}
              className="bg-slate-800/30 border border-slate-700/50 rounded-2xl p-6 relative overflow-hidden"
            >
              <div className="absolute -right-4 -top-4 w-24 h-24 bg-purple-500/10 rounded-full blur-[20px]"></div>
              <div className="flex items-center gap-3 mb-4 relative z-10">
                <Eye className="w-6 h-6 text-purple-400" />
                <h3 className="text-xl font-bold text-white">Explainable AI</h3>
              </div>
              <p className="text-slate-400 text-sm mb-4 min-h-[40px]">
                Powered by Google Gemini. Translates complex log vectors into human-readable narratives.
              </p>
              <div className="bg-[#0b1120] rounded-lg p-3 border border-purple-500/20">
                <p className="text-slate-300 text-xs font-mono leading-relaxed">
                  <span className="text-purple-400 font-bold">Analysis:</span> "The sudden spike in /api/login requests from RU originates across 12 distributed nodes. This behavior strongly suggests a coordinated credential stuffing attack..."
                </p>
              </div>
            </motion.div>

            {/* Self-Healing */}
            <motion.div 
              initial={{ opacity: 0, y: 30 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.4 }}
              className="bg-slate-800/30 border border-slate-700/50 rounded-2xl p-6 flex flex-col justify-between relative"
            >
              <div>
                <div className="flex items-center gap-3 mb-4">
                  <Zap className="w-6 h-6 text-emerald-400" />
                  <h3 className="text-xl font-bold text-white">Self-Healing</h3>
                </div>
                <p className="text-slate-400 text-sm mb-4">
                  Autonomous threat remediation prevents data breaches before they escalate.
                </p>
              </div>
              <div className="space-y-2">
                <div className="flex items-center gap-3 bg-emerald-500/10 px-3 py-2 rounded-lg border border-emerald-500/20">
                  <CheckCircle className="w-4 h-4 text-emerald-500" />
                  <span className="text-emerald-100 text-sm font-medium">Dynamic Rate Limiting applied</span>
                </div>
                <div className="flex items-center gap-3 bg-slate-800/50 px-3 py-2 rounded-lg border border-slate-700">
                  <Lock className="w-4 h-4 text-slate-400" />
                  <span className="text-slate-300 text-sm">IP 192.168.1.4 Blocked (Firewall)</span>
                </div>
              </div>
            </motion.div>

          </div>
        </div>

      </div>
    </div>
  );
}
