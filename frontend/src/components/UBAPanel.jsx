import React from 'react';
import { motion } from 'framer-motion';
import { UserCheck, MapPin, Clock, Smartphone } from 'lucide-react';

const UBAPanel = () => {
    return (
        <div className="bg-slate-900/50 backdrop-blur-xl border border-slate-800 rounded-2xl p-6">
            <h3 className="text-slate-300 font-bold mb-6 flex items-center gap-2">
                <UserCheck className="w-5 h-5 text-blue-400" />
                User Behavior Analytics (UBA)
            </h3>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                {/* Mock Chart Visualization - using CSS bars for simplicity */}
                <div className="space-y-4">
                    <h4 className="text-xs text-slate-500 uppercase tracking-wider font-semibold">Login Time Distribution</h4>
                    <div className="h-32 flex items-end gap-2 border-b border-slate-700/50 pb-2 relative">
                        {/* Normal Curve (Approximated visual) */}
                        <div className="absolute inset-0 flex items-end opacity-20 pointer-events-none">
                            {[10, 20, 40, 60, 80, 90, 80, 50, 20, 10].map((h, i) => (
                                <div key={i} style={{ height: `${h}%` }} className="flex-1 bg-blue-500 rounded-t-sm mx-[1px]" />
                            ))}
                        </div>

                        {/* Current User Bar - Anomaly */}
                        <div className="absolute left-[80%] bottom-0 w-8 h-[95%] bg-rose-500/20 border border-rose-500 rounded-t-md flex flex-col justify-end items-center group">
                            <span className="text-[10px] text-rose-400 font-bold mb-1 opacity-100">Now</span>
                            <div className="absolute bottom-full mb-2 bg-rose-950 text-rose-400 text-xs px-2 py-1 rounded border border-rose-500/50 whitespace-nowrap opacity-0 group-hover:opacity-100 transition-opacity">
                                Unusual Time: 3:00 AM
                            </div>
                        </div>
                    </div>
                </div>

                {/* Behavioral Details */}
                <div className="space-y-4">
                    <div className="flex items-center justify-between p-3 bg-slate-800/30 rounded-lg border border-slate-700/30">
                        <div className="flex items-center gap-3">
                            <MapPin className="w-4 h-4 text-slate-400" />
                            <div>
                                <p className="text-slate-300 text-sm font-medium">Location</p>
                                <p className="text-slate-500 text-xs">New York, US (Usual)</p>
                            </div>
                        </div>
                        <span className="text-emerald-500 text-xs font-bold bg-emerald-500/10 px-2 py-1 rounded-full">MATCH</span>
                    </div>

                    <div className="flex items-center justify-between p-3 bg-rose-900/10 rounded-lg border border-rose-500/20">
                        <div className="flex items-center gap-3">
                            <Clock className="w-4 h-4 text-rose-400" />
                            <div>
                                <p className="text-rose-200 text-sm font-medium">Access Time</p>
                                <p className="text-rose-400/70 text-xs">3:42 AM (Unusual)</p>
                            </div>
                        </div>
                        <span className="text-rose-500 text-xs font-bold bg-rose-500/10 px-2 py-1 rounded-full">ANOMALY</span>
                    </div>

                    <div className="flex items-center justify-between p-3 bg-slate-800/30 rounded-lg border border-slate-700/30">
                        <div className="flex items-center gap-3">
                            <Smartphone className="w-4 h-4 text-slate-400" />
                            <div>
                                <p className="text-slate-300 text-sm font-medium">Device</p>
                                <p className="text-slate-500 text-xs">MacBook Pro M1 (Known)</p>
                            </div>
                        </div>
                        <span className="text-emerald-500 text-xs font-bold bg-emerald-500/10 px-2 py-1 rounded-full">MATCH</span>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default UBAPanel;
