import React, { useEffect, useState, useRef, Suspense, lazy } from "react";
import { motion, AnimatePresence } from "framer-motion";
import {
  ShieldAlert, ShieldCheck, Activity, Server, AlertOctagon,
  ArrowUpDown, Filter, Search, RefreshCw, Zap
} from "lucide-react";

import TopNav from "./components/TopNav";
import ViewTabs from "./components/ViewTabs";
import StatCard from "./components/StatCard";
import AlertRow from "./components/AlertRow";
import SelfHealingPanel from "./components/SelfHealingPanel";
import LogStream from "./components/LogStream";
import AIAgentPanel from "./components/AIAgentPanel";
import AmbientBackground from "./components/AmbientBackground";
import { OfflineBanner, AlertRowSkeleton } from "./components/OfflineBanner";

import {
  fetchAlerts, fetchStats, fetchHealingStatus,
  toggleHealingModule, createEventStream
} from "./api";

// Lazy-load heavier visual analytics components
const AttackMap = lazy(() => import("./components/AttackMap"));
const ThreatHeatmap = lazy(() => import("./components/ThreatHeatmap"));
const UBAPanel = lazy(() => import("./components/UBAPanel"));

export default function Dashboard() {
  const [activeTab, setActiveTab] = useState("overview");
  const [alerts, setAlerts] = useState([]);
  const [logs, setLogs] = useState([]);
  const [stats, setStats] = useState({
    logs_analyzed: 0,
    active_threats: 0,
    critical_threats: 0,
    system_health: 100,
    alerts_by_severity: { CRITICAL: 0, HIGH: 0, MEDIUM: 0, LOW: 0 },
    per_hour_buckets: [],
    per_signal_counts: {},
    per_country_counts: {}
  });

  const [healingConfig, setHealingConfig] = useState({
    block_ip: false,
    disable_user: false,
    rate_limit: true
  });
  const [healingLogs, setHealingLogs] = useState([]);
  const [blockedCount, setBlockedCount] = useState(0);
  const [disabledCount, setDisabledCount] = useState(0);

  // Connectivity state
  const [isSseConnected, setIsSseConnected] = useState(true);
  const [isApiOffline, setIsApiOffline] = useState(false);

  // Filters & Controls
  const [severityFilter, setSeverityFilter] = useState("ALL");
  const [searchTerm, setSearchTerm] = useState("");
  const [sortBy, setSortBy] = useState("newest"); // "newest" | "risk"
  const [displayLimit, setDisplayLimit] = useState(15);
  const [toastMessage, setToastMessage] = useState(null);
  const [criticalEdgeGlow, setCriticalEdgeGlow] = useState(false);

  // Initial load & Real-time SSE Stream Connection
  useEffect(() => {
    let eventSource = null;
    let fallbackPollTimer = null;

    const loadInitialData = async () => {
      try {
        const [alertsData, statsData, healingData] = await Promise.allSettled([
          fetchAlerts(),
          fetchStats(),
          fetchHealingStatus()
        ]);

        if (alertsData.status === "fulfilled" && Array.isArray(alertsData.value)) {
          setAlerts(alertsData.value);
        }
        if (statsData.status === "fulfilled" && statsData.value) {
          setStats(statsData.value);
        }
        if (healingData.status === "fulfilled" && healingData.value?.config) {
          setHealingConfig(healingData.value.config.config || {});
          setBlockedCount(healingData.value.config.blocked_ips_count || 0);
          setDisabledCount(healingData.value.config.disabled_users_count || 0);
          setHealingLogs(healingData.value.recent_logs || []);
        }
        setIsApiOffline(false);
      } catch (err) {
        setIsApiOffline(true);
      }
    };

    loadInitialData();

    // Initialize SSE streaming
    const setupStream = () => {
      eventSource = createEventStream(
        (type, data) => {
          setIsSseConnected(true);
          setIsApiOffline(false);

          if (type === "stats") {
            setStats(data);
          } else if (type === "initial_alerts") {
            if (Array.isArray(data)) setAlerts(data);
          } else if (type === "alert") {
            setAlerts((prev) => [data, ...prev]);

            // Trigger notification banner
            setToastMessage(`🚨 New Threat: ${data.signals?.join(", ") || "Anomaly"} from ${data.ip}`);
            setTimeout(() => setToastMessage(null), 4000);

            // Trigger edge glow if critical
            if (data.severity === "CRITICAL") {
              setCriticalEdgeGlow(true);
              setTimeout(() => setCriticalEdgeGlow(false), 2500);
            }
          } else if (type === "alert_grouped") {
            setAlerts((prev) =>
              prev.map((a) =>
                a._id === data.alert_id
                  ? {
                      ...a,
                      event_count: data.count,
                      last_seen: data.last_seen,
                      severity: data.severity
                    }
                  : a
              )
            );
          } else if (type === "alert_updated") {
            const targetId = String(data.alert?._id || data.alert_id || data._id || "");
            const targetSummary = data.alert?.summary || data.summary;
            setAlerts((prev) =>
              prev.map((a) =>
                String(a._id) === targetId
                  ? { ...a, ...(data.alert || {}), summary: targetSummary }
                  : a
              )
            );
          } else if (type === "log") {
            setLogs((prev) => {
              const updated = [...prev, data];
              return updated.length > 200 ? updated.slice(updated.length - 200) : updated;
            });
          } else if (type === "healing_config") {
            setHealingConfig(data);
          } else if (type === "healing_executed") {
            setAlerts((prev) =>
              prev.map((a) => (a._id === data.alert_id ? { ...a, remediated: true } : a))
            );
          }
        },
        () => {
          setIsSseConnected(false);
          // If SSE fails, establish polling fallback
          if (!fallbackPollTimer) {
            fallbackPollTimer = setInterval(loadInitialData, 5000);
          }
        }
      );
    };

    setupStream();

    return () => {
      if (eventSource) eventSource.close();
      if (fallbackPollTimer) clearInterval(fallbackPollTimer);
    };
  }, []);

  const handleToggleHealing = async (module) => {
    const nextVal = !healingConfig[module];
    setHealingConfig((prev) => ({ ...prev, [module]: nextVal }));
    try {
      await toggleHealingModule(module, nextVal);
    } catch (err) {
      // Revert on error
      setHealingConfig((prev) => ({ ...prev, [module]: !nextVal }));
    }
  };

  // Filtered & Sorted Alerts
  const filteredAlerts = alerts
    .filter((a) => {
      if (severityFilter !== "ALL" && a.severity !== severityFilter) return false;
      if (searchTerm) {
        const query = searchTerm.toLowerCase();
        const matchesIp = a.ip?.toLowerCase().includes(query);
        const matchesUser = a.user?.toLowerCase().includes(query);
        const matchesSig = a.signals?.some((s) => s.toLowerCase().includes(query));
        const matchesCountry = a.country?.toLowerCase().includes(query);
        if (!matchesIp && !matchesUser && !matchesSig && !matchesCountry) return false;
      }
      return true;
    })
    .sort((a, b) => {
      if (sortBy === "risk") {
        return (b.risk_score || 0) - (a.risk_score || 0);
      }
      return (b.timestamp || b.last_seen || 0) - (a.timestamp || a.last_seen || 0);
    });

  const latestAlert = alerts[0] || null;

  return (
    <div className="min-h-screen bg-[#070d18] text-slate-100 font-sans selection:bg-sky-500/30 selection:text-white relative">
      {/* Ambient background with dynamic threat level tint */}
      <AmbientBackground threatLevel={stats.critical_threats * 25 + stats.active_threats * 5} />

      {/* Screen-edge glow on CRITICAL alert entrance */}
      <AnimatePresence>
        {criticalEdgeGlow && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 pointer-events-none z-50 border-4 border-rose-500 shadow-[inset_0_0_80px_rgba(244,63,94,0.6)]"
          />
        )}
      </AnimatePresence>

      {/* Reconnecting / Offline Banner */}
      <OfflineBanner isOffline={isApiOffline} onRetry={() => window.location.reload()} />

      {/* Global Toast Alert */}
      <AnimatePresence>
        {toastMessage && (
          <motion.div
            initial={{ opacity: 0, y: -20, x: "-50%" }}
            animate={{ opacity: 1, y: 0, x: "-50%" }}
            exit={{ opacity: 0, y: -20, x: "-50%" }}
            className="fixed top-20 left-1/2 z-50 bg-[#0d172e] border border-rose-500/40 text-white text-xs font-mono font-bold px-5 py-2.5 rounded-full shadow-2xl flex items-center gap-2 shadow-rose-950/60"
          >
            <span>{toastMessage}</span>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Top Navigation */}
      <TopNav
        searchTerm={searchTerm}
        setSearchTerm={setSearchTerm}
        isConnected={isSseConnected}
      />

      {/* View Tabs */}
      <ViewTabs activeTab={activeTab} onChange={setActiveTab} />

      {/* Main Content Area */}
      <main className="relative z-10 p-4 sm:p-6 max-w-[1920px] mx-auto">
        <AnimatePresence mode="wait">
          {activeTab === "overview" && (
            <motion.div
              key="overview"
              initial={{ opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -8 }}
              className="space-y-6"
            >
              {/* Stat Cards Grid (4 responsive columns) */}
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
                <StatCard
                  title="Logs Analyzed"
                  value={stats.logs_analyzed}
                  variant="blue"
                  delta={stats.logs_analyzed > 0 ? 5 : 0}
                  history={stats.per_hour_buckets.map((b) => b.count)}
                />
                <StatCard
                  title="Active Threats"
                  value={stats.active_threats}
                  variant="amber"
                  delta={stats.active_threats > 0 ? 12 : 0}
                />
                <StatCard
                  title="Critical Alerts"
                  value={stats.critical_threats}
                  variant="rose"
                  delta={stats.critical_threats > 0 ? 25 : 0}
                />
                <StatCard
                  title="System Health Score"
                  value={`${stats.system_health}%`}
                  variant="emerald"
                  delta={stats.system_health === 100 ? 0 : -3}
                />
              </div>

              {/* Central Grid: Alerts Stream (8 cols) + AI & Logs (4 cols) */}
              <div className="grid grid-cols-1 xl:grid-cols-12 gap-6 items-start">
                {/* Left 8 Cols: Threat Stream */}
                <div className="xl:col-span-8 space-y-4">
                  {/* Filter & Sort Bar */}
                  <div className="p-4 rounded-2xl bg-[#0d1527] border border-slate-800 flex flex-wrap items-center justify-between gap-3 shadow-md">
                    <div className="flex items-center gap-2">
                      <Filter className="w-4 h-4 text-sky-400" />
                      <span className="text-xs font-bold text-white uppercase tracking-wider">Severity:</span>
                      <div className="flex bg-slate-800/80 rounded-xl p-0.5 border border-slate-700/60">
                        {["ALL", "CRITICAL", "HIGH", "MEDIUM", "LOW"].map((lvl) => (
                          <button
                            key={lvl}
                            onClick={() => setSeverityFilter(lvl)}
                            className={`px-3 py-1 rounded-lg text-[11px] font-bold transition-all ${
                              severityFilter === lvl
                                ? "bg-sky-500 text-white shadow-sm"
                                : "text-slate-400 hover:text-slate-200"
                            }`}
                          >
                            {lvl}
                          </button>
                        ))}
                      </div>
                    </div>

                    <div className="flex items-center gap-3">
                      <div className="flex items-center gap-1.5 text-xs text-slate-400">
                        <ArrowUpDown className="w-3.5 h-3.5 text-slate-500" />
                        <span className="text-[11px]">Sort:</span>
                        <select
                          value={sortBy}
                          onChange={(e) => setSortBy(e.target.value)}
                          className="bg-slate-800 border border-slate-700 rounded-lg px-2 py-1 text-xs text-white outline-none focus:border-sky-500"
                        >
                          <option value="newest">Most Recent</option>
                          <option value="risk">Highest Risk</option>
                        </select>
                      </div>

                      <span className="text-xs font-mono text-slate-500">
                        Showing {Math.min(filteredAlerts.length, displayLimit)} of {filteredAlerts.length}
                      </span>
                    </div>
                  </div>

                  {/* Alerts List */}
                  <div className="space-y-3">
                    <AnimatePresence mode="popLayout">
                      {isApiOffline && alerts.length === 0 ? (
                        <div className="space-y-3">
                          <AlertRowSkeleton />
                          <AlertRowSkeleton />
                          <AlertRowSkeleton />
                        </div>
                      ) : filteredAlerts.length === 0 ? (
                        <motion.div
                          initial={{ opacity: 0 }}
                          animate={{ opacity: 1 }}
                          className="py-16 text-center text-slate-500 border border-dashed border-slate-800 rounded-2xl bg-[#0d1527]/40 p-8"
                        >
                          <ShieldCheck className="w-10 h-10 mx-auto mb-2 text-emerald-400/50" />
                          <div className="text-sm font-semibold text-slate-300">No active threats detected</div>
                          <p className="text-xs text-slate-500 mt-1 max-w-sm mx-auto">
                            Cloud telemetry is currently healthy. Incoming events are monitored in real time.
                          </p>
                        </motion.div>
                      ) : (
                        filteredAlerts.slice(0, displayLimit).map((alert) => (
                          <AlertRow
                            key={alert._id || `${alert.ip}-${alert.timestamp}`}
                            alert={alert}
                            onRemediated={(id) => {
                              setAlerts((prev) =>
                                prev.map((a) => (a._id === id ? { ...a, remediated: true } : a))
                              );
                            }}
                          />
                        ))
                      )}
                    </AnimatePresence>

                    {/* Load More Button */}
                    {filteredAlerts.length > displayLimit && (
                      <div className="pt-2 text-center">
                        <button
                          onClick={() => setDisplayLimit((prev) => prev + 15)}
                          className="px-6 py-2 rounded-xl bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-xs font-semibold border border-slate-700 transition-colors"
                        >
                          Load More Alerts ({filteredAlerts.length - displayLimit} remaining)
                        </button>
                      </div>
                    )}
                  </div>
                </div>

                {/* Right 4 Cols: Autonomous Agent & Live Feed */}
                <div className="xl:col-span-4 space-y-6">
                  {/* AI Agent Panel */}
                  <AIAgentPanel
                    latestAlert={latestAlert}
                    activeThreatsCount={stats.active_threats}
                  />

                  {/* Real SSE Log Stream */}
                  <LogStream logs={logs} />
                </div>
              </div>
            </motion.div>
          )}

          {activeTab === "analytics" && (
            <motion.div
              key="analytics"
              initial={{ opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -8 }}
              className="space-y-6"
            >
              <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
                {/* 8 Cols: Attack Map */}
                <div className="lg:col-span-8 h-[540px]">
                  <Suspense
                    fallback={
                      <div className="h-full bg-[#0d1527] border border-slate-800 rounded-2xl flex items-center justify-center text-xs text-slate-500">
                        Loading Global Attack Vector Map...
                      </div>
                    }
                  >
                    <AttackMap alerts={alerts} />
                  </Suspense>
                </div>

                {/* 4 Cols: UBA Analysis */}
                <div className="lg:col-span-4 min-h-[540px]">
                  <Suspense
                    fallback={
                      <div className="h-full bg-[#0d1527] border border-slate-800 rounded-2xl flex items-center justify-center text-xs text-slate-500">
                        Loading User Behavior Analytics...
                      </div>
                    }
                  >
                    <UBAPanel alerts={alerts} />
                  </Suspense>
                </div>

                {/* 12 Cols: Real Threat Heatmap */}
                <div className="lg:col-span-12 min-h-[300px]">
                  <Suspense
                    fallback={
                      <div className="h-full bg-[#0d1527] border border-slate-800 rounded-2xl flex items-center justify-center text-xs text-slate-500">
                        Loading Threat Vector Heatmap...
                      </div>
                    }
                  >
                    <ThreatHeatmap
                      hourBuckets={stats.per_hour_buckets}
                      signalCounts={stats.per_signal_counts}
                    />
                  </Suspense>
                </div>
              </div>
            </motion.div>
          )}

          {activeTab === "healing" && (
            <motion.div
              key="healing"
              initial={{ opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -8 }}
            >
              <SelfHealingPanel
                config={healingConfig}
                onToggle={handleToggleHealing}
                logs={healingLogs}
                blockedCount={blockedCount}
                disabledCount={disabledCount}
              />
            </motion.div>
          )}
        </AnimatePresence>
      </main>
    </div>
  );
}
