import React, { useEffect, useState } from "react";
import { fetchAlerts, fetchHealingStatus, toggleHealingModule } from "./api";
import {

  ShieldAlert, ShieldCheck, Activity, Server, User, Globe, Info,
  LayoutDashboard, Lock, FileWarning, Network, Shield,
  DoorOpenIcon, Cpu, AlertOctagon, TrendingUp,
  BarChart3, Settings, Zap, PlayCircle, Eye, Hand
} from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";
import TopNav from "./components/TopNav";
import AIAgentPanel from "./components/AIAgentPanel";
import Timeline from "./components/Timeline";
import ThreatHeatmap from "./components/ThreatHeatmap";
import UBAPanel from "./components/UBAPanel";
import ExplainableAI from "./components/ExplainableAI";
import AttackMap from "./components/AttackMap";

const severityConfig = {
  LOW: { color: "text-emerald-400", bg: "bg-emerald-500/10", border: "border-emerald-500/20", label: "LOW" },
  MEDIUM: { color: "text-amber-400", bg: "bg-amber-500/10", border: "border-amber-500/20", label: "MEDIUM" },
  HIGH: { color: "text-orange-400", bg: "bg-orange-500/10", border: "border-orange-500/20", label: "HIGH" },
  CRITICAL: { color: "text-rose-500", bg: "bg-rose-500/10", border: "border-rose-500/20", label: "CRITICAL" }
};

// Mock Stream Data
const mockStreamLogs = [
  { time: "18:24:01", type: "INFO", msg: "User login successful (admin)" },
  { time: "18:24:05", type: "WARN", msg: "Rate limit threshold approaching (API-Gateway)" },
  { time: "18:24:12", type: "INFO", msg: "Health check passed (Service-A)" },
  { time: "18:24:28", type: "ERR", msg: "Failed login attempt (root) from 192.168.1.105" },
];

function StatCard({ title, value, icon: Icon, color, trend }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      whileHover={{ y: -5 }}
      className="bg-slate-900/50 backdrop-blur-xl border border-slate-800 p-6 rounded-2xl relative overflow-hidden group"
    >
      <div className={`absolute -right-6 -top-6 w-24 h-24 rounded-full ${color} opacity-10 group-hover:scale-150 transition-transform duration-500`} />

      <div className="flex justify-between items-start mb-4">
        <div className={`p-3 rounded-lg ${color} bg-opacity-20`}>
          <Icon className={`w-6 h-6 ${color.replace('bg-', 'text-')}`} />
        </div>
        {trend && (
          <div className="flex items-center gap-1 text-emerald-400 text-xs font-bold bg-emerald-500/10 px-2 py-1 rounded-full">
            <TrendingUp className="w-3 h-3" />
            {trend}
          </div>
        )}
      </div>

      <h3 className="text-slate-400 text-sm font-medium mb-1">{title}</h3>
      <div className="text-3xl font-bold text-white">{value}</div>
    </motion.div>
  );
}

function RiskMeter({ score }) {
  const radius = 30;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (score / 100) * circumference;

  let color = "text-emerald-500";
  if (score > 40) color = "text-amber-500";
  if (score > 70) color = "text-rose-500";

  return (
    <div className="relative flex items-center justify-center w-20 h-20">
      <svg className="transform -rotate-90 w-full h-full">
        <circle cx="40" cy="40" r={radius} stroke="currentColor" strokeWidth="6" fill="transparent" className="text-slate-800" />
        <motion.circle
          initial={{ strokeDashoffset: circumference }}
          animate={{ strokeDashoffset: offset }}
          transition={{ duration: 1.5, ease: "easeOut" }}
          cx="40" cy="40" r={radius}
          stroke="currentColor" strokeWidth="6" fill="transparent"
          className={`${color} drop-shadow-[0_0_10px_rgba(255,255,255,0.2)]`}
          strokeDasharray={circumference}
          strokeLinecap="round"
        />
      </svg>
      <div className={`absolute text-sm font-bold ${color}`}>{score}</div>
    </div>
  );
}

function SelfHealingControl({ label, isActive, onToggle }) {
  return (
    <div className="flex items-center justify-between p-3 bg-slate-800/30 border border-slate-700/50 rounded-lg">
      <div className="flex items-center gap-3">
        <div className={`p-2 rounded-full ${isActive ? 'bg-emerald-500/20' : 'bg-slate-700/50'}`}>
          <Zap className={`w-4 h-4 ${isActive ? 'text-emerald-400' : 'text-slate-500'}`} />
        </div>
        <span className="text-slate-300 text-sm font-medium">{label}</span>
      </div>
      <button
        onClick={onToggle}
        className={`w-10 h-5 rounded-full relative transition-colors duration-300 ${isActive ? 'bg-emerald-500' : 'bg-slate-700'}`}
      >
        <motion.div
          layout
          className="absolute top-1 bottom-1 w-3 h-3 bg-white rounded-full shadow-md"
          initial={false}
          animate={{ left: isActive ? "calc(100% - 16px)" : "4px" }}
        />
      </button>
    </div>
  );
}

function Dashboard() {
  const [alerts, setAlerts] = useState([]);
  const [stats, setStats] = useState({ total: 0, critical: 0, high: 0, health: '98%' });
  const [activeFilter, setActiveFilter] = useState("all");
  const [view, setView] = useState("overview"); // 'overview' | 'analytics'

  const [autoResponse, setAutoResponse] = useState({ block_ip: false, disable_user: false, rate_limit: true });
  const [healingLogs, setHealingLogs] = useState([]);
  const [analyticsView, setAnalyticsView] = useState("map"); // 'map' | 'heatmap'

  useEffect(() => {
    const loadData = async () => {
      // 1. Alerts
      try {
        const data = await fetchAlerts();
        setAlerts(data);
        const total = data.length;
        const critical = data.filter(a => a.severity === 'CRITICAL').length;
        const high = data.filter(a => a.severity === 'HIGH').length;
        setStats({ total, critical, high, health: critical > 0 ? '85%' : '98%' });
      } catch (e) { console.error(e) }

      // 2. Healing Status
      try {
        const healingData = await fetchHealingStatus();
        if (healingData && healingData.status === "ONLINE") {
          setAutoResponse(healingData.config.config);
          setHealingLogs(healingData.recent_logs);
        }
      } catch (e) { console.error(e) }
    };

    loadData();
    const interval = setInterval(loadData, 3000);
    return () => clearInterval(interval);
  }, []);

  const handleHealingToggle = async (module) => {
    const newState = !autoResponse[module];
    setAutoResponse(prev => ({ ...prev, [module]: newState })); // Optimistic UI

    // Call API
    await toggleHealingModule(module, newState);
  };

  const filteredAlerts = activeFilter === 'all'
    ? alerts
    : alerts.filter(a => a.severity === activeFilter);

  return (
    <div className="min-h-screen bg-[#0b1120] text-slate-100 font-sans selection:bg-blue-500/30">
      {/* Background Gradient Mesh */}
      <div className="fixed inset-0 z-0 pointer-events-none">
        <div className="absolute top-0 left-1/4 w-[500px] h-[500px] bg-blue-600/10 rounded-full blur-[100px]" />
        <div className="absolute bottom-0 right-1/4 w-[500px] h-[500px] bg-indigo-600/10 rounded-full blur-[100px]" />
      </div>

      <TopNav />

      {/* View Tabs */}
      <div className="relative z-20 px-6 pt-6 border-b border-slate-800 bg-[#0b1120]/50 backdrop-blur-sm sticky top-16">
        <div className="flex gap-6">
          {[
            { id: 'overview', label: 'Live Dashboard', icon: LayoutDashboard },
            { id: 'analytics', label: 'Deep Analytics', icon: BarChart3 },
            { id: 'settings', label: 'System & Healing', icon: Settings },
          ].map(tab => (
            <button
              key={tab.id}
              onClick={() => setView(tab.id)}
              className={`pb-4 px-2 text-sm font-medium flex items-center gap-2 border-b-2 transition-all ${view === tab.id
                ? 'border-blue-500 text-blue-400'
                : 'border-transparent text-slate-400 hover:text-slate-200'
                }`}
            >
              <tab.icon className="w-4 h-4" />
              {tab.label}
            </button>
          ))}
        </div>
      </div>

      <main className="relative z-10 p-6 max-w-[1920px] mx-auto">
        <AnimatePresence mode="wait">

          {view === 'overview' && (
            <motion.div
              key="overview"
              initial={{ opacity: 0, x: -20 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: 20 }}
              className="grid grid-cols-12 gap-6"
            >
              {/* Left Column: Stats & Alerts (8 cols) */}
              <div className="col-span-12 xl:col-span-8 flex flex-col gap-6">

                {/* Stats Row */}
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                  <StatCard title="Logs Analyzed" value={stats.total * 124 || "15.2k"} icon={Activity} color="bg-blue-500" trend="+12%" />
                  <StatCard title="Active Threats" value={stats.total} icon={ShieldAlert} color="bg-amber-500" />
                  <StatCard title="Critical Alerts" value={stats.critical} icon={AlertOctagon} color="bg-rose-500" />
                  <StatCard title="System Health" value={stats.health} icon={Server} color="bg-emerald-500" />
                </div>

                {/* Alerts Section */}
                <div className="bg-slate-900/50 backdrop-blur-xl border border-slate-800 rounded-2xl p-6 min-h-[500px]">
                  <div className="flex justify-between items-center mb-6">
                    <h2 className="text-xl font-bold flex items-center gap-2">
                      <ShieldCheck className="w-5 h-5 text-blue-400" />
                      Detected Threats
                    </h2>
                    <div className="flex bg-slate-800/50 rounded-lg p-1">
                      {['all', 'CRITICAL', 'HIGH'].map(filter => (
                        <button key={filter} onClick={() => setActiveFilter(filter)} className={`px-3 py-1.5 rounded-md text-xs font-semibold uppercase transition-all ${activeFilter === filter ? 'bg-blue-600 text-white shadow-lg' : 'text-slate-400 hover:text-slate-200'}`}>{filter}</button>
                      ))}
                    </div>
                  </div>

                  <div className="space-y-3">
                    <AnimatePresence mode="popLayout">
                      {filteredAlerts.length === 0 ? (
                        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="py-12 text-center text-slate-500 border-2 border-dashed border-slate-800 rounded-xl">
                          <ShieldCheck className="w-12 h-12 mx-auto mb-3 opacity-20" />
                          <p>No active threats matching filter.</p>
                        </motion.div>
                      ) : filteredAlerts.map((alert, idx) => {
                        const config = severityConfig[alert.severity] || severityConfig.LOW;
                        const isCritical = alert.severity === 'CRITICAL';
                        const riskScore = alert.risk_score || (isCritical ? 95 : 65);

                        return (
                          <motion.div key={alert._id || idx} layout initial={{ opacity: 0, x: -20 }}
                            animate={isCritical ? { opacity: 1, x: [0, -5, 5, -5, 5, 0] } : { opacity: 1, x: 0 }}
                            transition={isCritical ? { duration: 0.5, times: [0, 0.2, 0.4, 0.6, 0.8, 1], repeat: Infinity, repeatDelay: 3 } : {}}
                            className={`bg-slate-800/30 border ${isCritical ? 'border-rose-500/50 shadow-[0_0_15px_rgba(244,63,94,0.1)]' : 'border-slate-700/50'} hover:border-blue-500/30 p-4 rounded-xl flex flex-col lg:flex-row items-center gap-4 group transition-all`}
                          >
                            <div className="hidden lg:block">
                              <RiskMeter score={riskScore} />
                            </div>
                            <div className="flex-1 w-full">
                              <div className="flex justify-between items-start mb-2">
                                <div className="flex items-center gap-2">
                                  <AlertOctagon className={`w-4 h-4 ${config.color}`} />
                                  <h4 className="text-slate-200 font-semibold text-sm">{alert.signals?.join(", ") || "Suspicious Activity"}</h4>
                                </div>
                                <span className={`px-2 py-1 rounded text-[10px] font-bold uppercase ${config.bg} ${config.color} border ${config.border}`}>{config.label}</span>
                              </div>
                              <div className="flex items-center gap-3 text-xs text-slate-500 mb-3 ml-6">
                                <span className="font-mono bg-slate-900 px-1 py-0.5 rounded">{alert.ip}</span>
                                • <span>{alert.user || "Unknown User"}</span>
                                • <span>{new Date().toLocaleTimeString()}</span>
                                {alert.country && (
                                  <>
                                    • <span className="text-slate-300 flex items-center gap-1" title={alert.city || "Unknown City"}>
                                      {alert.flag || "🌍"} {alert.country}
                                    </span>
                                  </>
                                )}
                              </div>
                              <div className="ml-6">
                                <ExplainableAI explanation={alert.summary} />
                              </div>
                            </div>
                          </motion.div>
                        )
                      })}
                    </AnimatePresence>
                  </div>
                </div>
              </div>

              {/* Right Column: AI & Activity (4 cols) */}
              <div className="col-span-12 xl:col-span-4 flex flex-col gap-6">
                <AIAgentPanel />

                {/* Live Stream Panel */}
                <div className="bg-slate-900/50 backdrop-blur-xl border border-slate-800 rounded-2xl p-6 flex flex-col h-[300px]">
                  <h3 className="text-slate-300 font-bold mb-4 flex items-center gap-2 text-sm">
                    <PlayCircle className="w-4 h-4 text-emerald-500" />
                    Live Log Stream
                  </h3>
                  <div className="flex-1 overflow-y-auto space-y-2 font-mono text-xs pr-2">
                    {mockStreamLogs.map((log, i) => (
                      <div key={i} className="flex gap-2 text-slate-400 border-b border-slate-800/50 pb-1">
                        <span className="text-slate-600">[{log.time}]</span>
                        <span className={log.type === 'ERR' ? 'text-rose-500' : log.type === 'WARN' ? 'text-amber-500' : 'text-blue-500'}>{log.type}</span>
                        <span>{log.msg}</span>
                      </div>
                    ))}
                    <div className="animate-pulse text-emerald-500/50">Listening for events...</div>
                  </div>
                </div>

                <div className="flex-1">
                  <Timeline />
                </div>
              </div>
            </motion.div>
          )}

          {view === 'analytics' && (
            <motion.div
              key="analytics"
              initial={{ opacity: 0 }} animate={{ opacity: 1 }}
              className="grid grid-cols-12 gap-6"
            >
              <div className="col-span-12 lg:col-span-8 h-[600px] flex flex-col gap-4">
                <div className="flex justify-end gap-2">
                  <button
                    onClick={() => setAnalyticsView("map")}
                    className={`px-3 py-1 text-xs rounded-full border ${analyticsView === 'map' ? 'bg-blue-600 border-blue-500 text-white' : 'border-slate-700 text-slate-400 hover:text-white'}`}
                  >
                    Global Map
                  </button>
                  <button
                    onClick={() => setAnalyticsView("heatmap")}
                    className={`px-3 py-1 text-xs rounded-full border ${analyticsView === 'heatmap' ? 'bg-blue-600 border-blue-500 text-white' : 'border-slate-700 text-slate-400 hover:text-white'}`}
                  >
                    Heatmap
                  </button>
                </div>

                {analyticsView === 'map' ? (
                  <AttackMap alerts={alerts} />
                ) : (
                  <ThreatHeatmap />
                )}
              </div>
              <div className="col-span-12 lg:col-span-4">
                <UBAPanel />
              </div>
              <div className="col-span-12 bg-slate-900/50 p-6 rounded-2xl border border-slate-800">
                <h3 className="text-slate-300 font-bold mb-4">Attack Vectors Analysis</h3>
                <div className="grid grid-cols-4 gap-4">
                  {['SQL Injection', 'Brute Force', 'XSS', 'DDoS'].map(v => (
                    <div key={v} className="bg-slate-800/50 p-4 rounded-lg border border-slate-700 hover:border-blue-500/50 transition-colors">
                      <div className="text-slate-400 text-xs uppercase mb-2">Vector</div>
                      <div className="text-white font-bold">{v}</div>
                      <div className="w-full bg-slate-700 h-1 mt-3 rounded-full overflow-hidden">
                        <div className="bg-blue-500 h-full" style={{ width: `${Math.random() * 80 + 20}%` }}></div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </motion.div>
          )}

          {view === 'settings' && (
            <motion.div
              key="settings"
              initial={{ opacity: 0 }} animate={{ opacity: 1 }}
              className="max-w-2xl mx-auto"
            >
              <div className="bg-slate-900/50 backdrop-blur-xl border border-slate-800 rounded-2xl p-8">
                <h2 className="text-xl font-bold text-white mb-6 flex items-center gap-2">
                  <Shield className="w-6 h-6 text-emerald-500" />
                  AI Auto-Response Controls
                </h2>
                <p className="text-slate-400 mb-8">
                  Configure how Sentinel-AI responds to detected threats autonomously.
                  <span className="block text-amber-500 text-xs mt-2 uppercase tracking-wide">⚠ Enabling these may affect legitimate traffic</span>
                </p>

                <div className="space-y-4">
                  <SelfHealingControl
                    label="Automatically Block High-Risk IPs (Firewall)"
                    isActive={autoResponse.block_ip}
                    onToggle={() => handleHealingToggle('block_ip')}
                  />
                  <SelfHealingControl
                    label="Disable Compromised User Sessions"
                    isActive={autoResponse.disable_user}
                    onToggle={() => handleHealingToggle('disable_user')}
                  />
                  <SelfHealingControl
                    label="Rate Limit API Abusers"
                    isActive={autoResponse.rate_limit}
                    onToggle={() => handleHealingToggle('rate_limit')}
                  />
                </div>

                <div className="mt-8 pt-6 border-t border-slate-800">
                  <h3 className="text-sm font-bold text-slate-300 mb-4">Compliance & Audit</h3>

                  <div className="bg-slate-950 p-4 rounded-lg font-mono text-xs text-slate-500 space-y-2 max-h-60 overflow-y-auto">
                    {healingLogs.length === 0 ? (
                      <p>No remediation actions taken yet.</p>
                    ) : (
                      healingLogs.map((log, i) => (
                        <div key={i} className="flex gap-2">
                          <span className="text-blue-500">[{new Date(log.timestamp).toLocaleTimeString()}]</span>
                          <span className="text-emerald-400">{log.action}</span>
                          <span className="text-slate-400">on {log.target}</span>
                          <span className="text-xs text-slate-600">({log.status})</span>
                        </div>
                      ))
                    )}
                  </div>
                </div>
              </div>
            </motion.div>
          )}

        </AnimatePresence>
      </main>
    </div>
  );
}

export default Dashboard;
