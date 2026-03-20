import React from 'react';
import { motion } from 'framer-motion';

const hours = Array.from({ length: 24 }, (_, i) => i);
const regions = ['US-East', 'EU-West', 'AP-South', 'SA-East'];

// Mock Data Generation
const generateHeatData = () => {
    return regions.map(region => ({
        region,
        values: hours.map(() => Math.floor(Math.random() * 100))
    }));
};

const data = generateHeatData();

const getIntensityColor = (value) => {
    if (value > 80) return 'bg-rose-500 shadow-[0_0_10px_rgba(244,63,94,0.5)]';
    if (value > 60) return 'bg-orange-500';
    if (value > 40) return 'bg-amber-500';
    if (value > 20) return 'bg-blue-500';
    return 'bg-slate-800'; // Low activity
};

const ThreatHeatmap = () => {
    return (
        <div className="bg-slate-900/50 backdrop-blur-xl border border-slate-800 rounded-2xl p-6 h-full">
            <h3 className="text-slate-300 font-bold mb-4 flex items-center gap-2">
                <span className="w-2 h-2 rounded-full bg-rose-500"></span>
                Global Attack Heatmap
            </h3>

            <div className="overflow-x-auto">
                <div className="min-w-[500px]">
                    {/* Header Row (Hours) */}
                    <div className="flex mb-2">
                        <div className="w-20 text-xs text-slate-500">Region</div>
                        {hours.map(h => (
                            <div key={h} className="flex-1 text-center text-[10px] text-slate-600 font-mono">
                                {h.toString().padStart(2, '0')}
                            </div>
                        ))}
                    </div>

                    {/* Data Rows */}
                    <div className="space-y-2">
                        {data.map((row, idx) => (
                            <motion.div
                                key={row.region}
                                initial={{ opacity: 0, x: -20 }}
                                animate={{ opacity: 1, x: 0 }}
                                transition={{ delay: idx * 0.1 }}
                                className="flex items-center gap-1"
                            >
                                <div className="w-20 text-xs text-slate-400 font-medium">{row.region}</div>
                                {row.values.map((val, hIdx) => (
                                    <motion.div
                                        key={hIdx}
                                        whileHover={{ scale: 1.5, zIndex: 10 }}
                                        className={`flex-1 h-8 rounded-sm ${getIntensityColor(val)} transition-colors duration-500 cursor-pointer relative group`}
                                    >
                                        {/* Tooltip */}
                                        <div className="absolute bottom-full left-1/2 -translate-x-1/2 mb-2 hidden group-hover:block bg-slate-900 text-white text-[10px] px-2 py-1 rounded border border-slate-700 whitespace-nowrap z-50">
                                            {val} attacks
                                        </div>
                                    </motion.div>
                                ))}
                            </motion.div>
                        ))}
                    </div>
                </div>
            </div>

            <div className="mt-4 flex gap-4 text-xs text-slate-500 justify-end">
                <div className="flex items-center gap-1"><div className="w-3 h-3 bg-slate-800 rounded-sm"></div> Low</div>
                <div className="flex items-center gap-1"><div className="w-3 h-3 bg-blue-500 rounded-sm"></div> Normal</div>
                <div className="flex items-center gap-1"><div className="w-3 h-3 bg-amber-500 rounded-sm"></div> Elevated</div>
                <div className="flex items-center gap-1"><div className="w-3 h-3 bg-rose-500 rounded-sm"></div> Critical</div>
            </div>
        </div>
    );
};

export default ThreatHeatmap;
