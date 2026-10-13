import React from "react";
import { motion } from "framer-motion";
import { LayoutDashboard, BarChart3, Settings } from "lucide-react";

export default function ViewTabs({ activeTab, onChange }) {
  const tabs = [
    { id: "overview", label: "Live Dashboard", icon: LayoutDashboard },
    { id: "analytics", label: "Threat Analytics", icon: BarChart3 },
    { id: "healing", label: "Self-Healing & Policies", icon: Settings },
  ];

  return (
    <div className="relative z-20 px-6 border-b border-slate-800 bg-[#070d18]/80 backdrop-blur-md sticky top-16 overflow-x-auto no-scrollbar">
      <div className="flex gap-4 min-w-max">
        {tabs.map((tab) => {
          const Icon = tab.icon;
          const isActive = activeTab === tab.id;
          return (
            <button
              key={tab.id}
              onClick={() => onChange(tab.id)}
              className={`relative py-3.5 px-3 text-xs md:text-sm font-semibold flex items-center gap-2 transition-colors duration-200 focus:outline-none ${
                isActive ? "text-sky-400" : "text-slate-400 hover:text-slate-200"
              }`}
            >
              <Icon className="w-4 h-4" />
              <span>{tab.label}</span>

              {/* Shared layout animated underline */}
              {isActive && (
                <motion.div
                  layoutId="tabUnderline"
                  className="absolute bottom-0 left-0 right-0 h-0.5 bg-gradient-to-r from-sky-500 to-indigo-500 rounded-full"
                  transition={{ type: "spring", stiffness: 400, damping: 30 }}
                />
              )}
            </button>
          );
        })}
      </div>
    </div>
  );
}
