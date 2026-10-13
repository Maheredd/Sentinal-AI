import React from "react";
import { Shield, Search, LogOut } from "lucide-react";
import { useAuth } from "../context/useAuth";

export default function TopNav({ searchTerm, setSearchTerm, isConnected = true }) {
  const { user, logout } = useAuth();

  return (
    <nav className="h-16 border-b border-slate-800 bg-[#070d18]/90 backdrop-blur-md sticky top-0 z-40 flex items-center justify-between px-6">
      <div className="flex items-center gap-3">
        <div className="bg-gradient-to-tr from-sky-500 to-indigo-600 p-2 rounded-xl shadow-lg shadow-sky-500/20">
          <Shield className="w-5 h-5 text-white" />
        </div>
        <div>
          <h1 className="text-base font-extrabold tracking-tight text-white flex items-center gap-1.5">
            <span>Sentinel</span>
            <span className="text-sky-400">.AI</span>
          </h1>
          <div className="text-[10px] text-slate-500 font-mono flex items-center gap-1">
            <span
              className={`w-1.5 h-1.5 rounded-full ${
                isConnected ? "bg-emerald-400 animate-pulse" : "bg-rose-500"
              }`}
            />
            <span>{isConnected ? "SSE STREAM LIVE" : "RECONNECTING"}</span>
          </div>
        </div>
      </div>

      <div className="flex items-center gap-4">
        <div className="hidden md:flex items-center gap-2 bg-[#0d1527] px-3.5 py-1.5 rounded-xl border border-slate-800 focus-within:border-sky-500/60 transition-colors w-72">
          <Search className="w-3.5 h-3.5 text-slate-500 shrink-0" />
          <input
            type="text"
            value={searchTerm || ""}
            onChange={(e) => setSearchTerm && setSearchTerm(e.target.value)}
            placeholder="Filter by IP, user, or threat signal..."
            className="bg-transparent border-none outline-none text-xs text-slate-200 placeholder-slate-500 w-full font-mono"
            aria-label="Filter alerts"
          />
        </div>

        <div className="flex items-center gap-3 pl-3 border-l border-slate-800">
          <div className="hidden sm:flex flex-col items-end text-xs">
            <span className="text-white font-semibold leading-tight">{user?.username || "Admin"}</span>
            <span className="text-[10px] text-sky-400 font-mono uppercase">Security Operator</span>
          </div>

          <button
            onClick={logout}
            className="p-2 rounded-xl bg-slate-800/60 hover:bg-rose-500/10 text-slate-400 hover:text-rose-400 border border-slate-700/60 hover:border-rose-500/30 transition-all text-xs flex items-center gap-1.5"
            title="Log out of Sentinel-AI"
            aria-label="Log out"
          >
            <LogOut className="w-3.5 h-3.5" />
            <span className="hidden sm:inline font-medium">Logout</span>
          </button>
        </div>
      </div>
    </nav>
  );
}
