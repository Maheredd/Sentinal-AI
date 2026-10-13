import React, { useState } from "react";
import { Shield, Lock, User, Eye, EyeOff, Loader2, Sparkles } from "lucide-react";
import { motion } from "framer-motion";
import { useNavigate } from "react-router-dom";
import { useAuth } from "./context/useAuth";

export default function Login() {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState(false);

  const { login } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!username || !password) {
      setError("Please provide username and password.");
      return;
    }

    setLoading(true);
    setError("");

    try {
      await login(username, password);
      setSuccess(true);
      setTimeout(() => {
        navigate("/dashboard");
      }, 600);
    } catch (err) {
      const msg = err.response?.data?.detail || "Invalid administrator credentials or connection refused.";
      setError(msg);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#070d18] flex items-center justify-center p-4 relative overflow-hidden">
      {/* Background animated grid */}
      <div
        className="absolute inset-0 opacity-[0.04] pointer-events-none"
        style={{
          backgroundImage:
            "linear-gradient(to right, #38bdf8 1px, transparent 1px), linear-gradient(to bottom, #38bdf8 1px, transparent 1px)",
          backgroundSize: "36px 36px"
        }}
      />

      {/* Ambient background glow */}
      <div className="absolute top-1/4 left-1/4 w-96 h-96 bg-sky-600/10 rounded-full blur-[120px] pointer-events-none" />
      <div className="absolute bottom-1/4 right-1/4 w-96 h-96 bg-indigo-600/10 rounded-full blur-[120px] pointer-events-none" />

      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{
          opacity: 1,
          y: 0,
          scale: success ? 0.96 : 1,
          x: error ? [-10, 10, -8, 8, -4, 4, 0] : 0
        }}
        transition={{ duration: 0.4 }}
        className="w-full max-w-md bg-[#0d1527] rounded-3xl border border-slate-800/80 p-8 shadow-2xl relative z-10 backdrop-blur-xl"
      >
        {/* Shield Scan Header */}
        <div className="flex flex-col items-center mb-8">
          <div className="relative w-20 h-20 mb-4 flex items-center justify-center">
            {/* Outer scan ring */}
            <motion.div
              animate={{ rotate: 360 }}
              transition={{ duration: 6, repeat: Infinity, ease: "linear" }}
              className="absolute inset-0 rounded-full border border-dashed border-sky-500/40"
            />

            {/* Inner pulsing core */}
            <div className="w-16 h-16 rounded-2xl bg-sky-500/10 border border-sky-500/30 flex items-center justify-center shadow-lg shadow-sky-500/10">
              <Shield className="w-8 h-8 text-sky-400" />
            </div>
          </div>

          <h1 className="text-2xl font-extrabold text-white tracking-tight flex items-center gap-1.5">
            <span>Sentinel</span>
            <span className="text-sky-400">.AI</span>
          </h1>
          <p className="text-slate-400 text-xs font-medium mt-1">Autonomous Cloud Defense Control Plane</p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-5">
          {/* Username Field */}
          <div className="space-y-1.5">
            <label className="text-xs font-semibold text-slate-300">Operator Username</label>
            <div className="relative">
              <User className="absolute left-3.5 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-500" />
              <input
                type="text"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                className="w-full bg-[#070d18] border border-slate-700/80 rounded-xl py-2.5 pl-10 pr-4 text-sm text-white font-mono placeholder:text-slate-600 focus:outline-none focus:border-sky-500 focus:ring-1 focus:ring-sky-500 transition-all"
                placeholder="admin"
                autoComplete="username"
                required
              />
            </div>
          </div>

          {/* Password Field with Show/Hide */}
          <div className="space-y-1.5">
            <label className="text-xs font-semibold text-slate-300">Master Password</label>
            <div className="relative">
              <Lock className="absolute left-3.5 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-500" />
              <input
                type={showPassword ? "text" : "password"}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full bg-[#070d18] border border-slate-700/80 rounded-xl py-2.5 pl-10 pr-10 text-sm text-white font-mono placeholder:text-slate-600 focus:outline-none focus:border-sky-500 focus:ring-1 focus:ring-sky-500 transition-all"
                placeholder="••••••••••••"
                autoComplete="current-password"
                required
              />
              <button
                type="button"
                onClick={() => setShowPassword(!showPassword)}
                className="absolute right-3.5 top-1/2 -translate-y-1/2 text-slate-500 hover:text-slate-300 transition-colors"
                aria-label={showPassword ? "Hide password" : "Show password"}
              >
                {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
              </button>
            </div>
          </div>

          {error && (
            <motion.div
              initial={{ opacity: 0, y: -6 }}
              animate={{ opacity: 1, y: 0 }}
              className="text-xs text-rose-300 bg-rose-500/10 border border-rose-500/30 rounded-xl p-3 leading-relaxed"
            >
              {error}
            </motion.div>
          )}

          {/* Submit Button */}
          <button
            type="submit"
            disabled={loading || success}
            className={`w-full py-3 rounded-xl font-bold text-xs uppercase tracking-wider text-white flex items-center justify-center gap-2 transition-all shadow-lg focus:outline-none focus:ring-2 focus:ring-sky-400 ${
              success
                ? "bg-emerald-600 shadow-emerald-500/20"
                : loading
                ? "bg-sky-600/50 cursor-wait"
                : "bg-sky-600 hover:bg-sky-500 active:scale-98 shadow-sky-600/25"
            }`}
          >
            {loading ? (
              <>
                <Loader2 className="w-4 h-4 animate-spin" />
                <span>Authenticating with Node...</span>
              </>
            ) : success ? (
              <>
                <Sparkles className="w-4 h-4" />
                <span>Access Granted</span>
              </>
            ) : (
              "Authenticate & Launch"
            )}
          </button>
        </form>
      </motion.div>
    </div>
  );
}
