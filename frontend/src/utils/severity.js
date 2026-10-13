import { ShieldCheck, ShieldAlert, AlertTriangle, AlertOctagon } from "lucide-react";

export const severityConfig = {
  LOW: {
    color: "text-emerald-400",
    bg: "bg-emerald-500/10",
    border: "border-emerald-500/30",
    bar: "bg-emerald-500",
    label: "LOW",
    icon: ShieldCheck
  },
  MEDIUM: {
    color: "text-amber-400",
    bg: "bg-amber-500/10",
    border: "border-amber-500/30",
    bar: "bg-amber-500",
    label: "MEDIUM",
    icon: ShieldAlert
  },
  HIGH: {
    color: "text-orange-400",
    bg: "bg-orange-500/10",
    border: "border-orange-500/30",
    bar: "bg-orange-500",
    label: "HIGH",
    icon: AlertTriangle
  },
  CRITICAL: {
    color: "text-rose-400",
    bg: "bg-rose-500/10",
    border: "border-rose-500/30",
    bar: "bg-rose-500",
    label: "CRITICAL",
    icon: AlertOctagon
  }
};
