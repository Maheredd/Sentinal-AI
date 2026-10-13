import React from "react";
import { AlertCircle, WifiOff, RefreshCw } from "lucide-react";

export function OfflineBanner({ isOffline, onRetry }) {
  if (!isOffline) return null;

  return (
    <div
      role="alert"
      className="bg-rose-500/10 border-b border-rose-500/30 text-rose-300 px-6 py-2.5 flex items-center justify-between text-xs font-medium sticky top-0 z-50 backdrop-blur-md"
    >
      <div className="flex items-center gap-2">
        <WifiOff className="w-4 h-4 text-rose-400 shrink-0" />
        <span>Backend API offline or reconnecting. Telemetry updates paused. Retrying connection...</span>
      </div>

      {onRetry && (
        <button
          onClick={onRetry}
          className="flex items-center gap-1 bg-rose-500/20 hover:bg-rose-500/30 text-rose-200 px-3 py-1 rounded-lg border border-rose-500/30 text-[11px] font-bold uppercase transition-colors"
        >
          <RefreshCw className="w-3 h-3 animate-spin" />
          <span>Retry</span>
        </button>
      )}
    </div>
  );
}

export function AlertRowSkeleton() {
  return (
    <div className="rounded-2xl border border-slate-800 bg-[#0d1527] p-4 flex items-center gap-4 animate-pulse">
      <div className="w-1.5 h-12 bg-slate-800 rounded-full" />
      <div className="w-20 h-6 bg-slate-800 rounded-lg" />
      <div className="flex-1 space-y-2">
        <div className="w-48 h-4 bg-slate-800 rounded" />
        <div className="w-32 h-3 bg-slate-800 rounded" />
      </div>
      <div className="w-24 h-4 bg-slate-800 rounded hidden sm:block" />
      <div className="w-16 h-8 bg-slate-800 rounded-lg" />
    </div>
  );
}
