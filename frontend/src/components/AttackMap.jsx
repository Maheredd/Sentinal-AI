import React, { useState } from "react";
import { ComposableMap, Geographies, Geography, Marker, ZoomableGroup } from "react-simple-maps";
import { Tooltip } from 'react-tooltip';
import { motion } from "framer-motion";

const geoUrl = "https://cdn.jsdelivr.net/npm/world-atlas@2/countries-110m.json";

const severityColor = {
    LOW: "#10b981", // Emerald-500
    MEDIUM: "#f59e0b", // Amber-500
    HIGH: "#f97316", // Orange-500
    CRITICAL: "#f43f5e" // Rose-500
};

const AttackMap = ({ alerts }) => {
    const [tooltipContent, setTooltipContent] = useState("");

    // Filter alerts that have valid lat/lon
    const mapAlerts = alerts.filter(a => a.lat && a.lon);

    return (
        <div className="bg-slate-900/50 backdrop-blur-xl border border-slate-800 rounded-2xl p-4 h-[600px] relative overflow-hidden flex flex-col">
            <h3 className="text-slate-300 font-bold mb-4 flex items-center gap-2 z-10">
                <span className="w-2 h-2 rounded-full bg-rose-500 animate-pulse"></span>
                Live Global Threat Map
            </h3>

            <div className="flex-1 w-full h-full relative cursor-move">
                <ComposableMap projection="geoMercator" projectionConfig={{ scale: 100 }}>
                    <ZoomableGroup center={[0, 20]} zoom={1}>
                        <Geographies geography={geoUrl}>
                            {({ geographies }) =>
                                geographies.map((geo) => (
                                    <Geography
                                        key={geo.rsmKey}
                                        geography={geo}
                                        fill="#1e293b" // slate-800
                                        stroke="#0f172a" // slate-900
                                        strokeWidth={0.5}
                                        style={{
                                            default: { outline: "none" },
                                            hover: { fill: "#334155", outline: "none" }, // slate-700
                                            pressed: { fill: "#475569", outline: "none" },
                                        }}
                                    />
                                ))
                            }
                        </Geographies>

                        {mapAlerts.map((alert, idx) => (
                            <Marker key={`${alert.ip}-${idx}`} coordinates={[alert.lon, alert.lat]}>
                                {alert.severity === 'CRITICAL' && (
                                    <motion.circle
                                        r={8}
                                        fill="none"
                                        stroke={severityColor[alert.severity]}
                                        strokeWidth={1}
                                        initial={{ opacity: 1, scale: 0.5 }}
                                        animate={{ opacity: 0, scale: 2 }}
                                        transition={{ duration: 1.5, repeat: Infinity }}
                                    />
                                )}
                                <circle
                                    r={4}
                                    fill={severityColor[alert.severity] || severityColor.LOW}
                                    stroke="#FFF"
                                    strokeWidth={1}
                                    data-tooltip-id="my-tooltip"
                                    data-tooltip-content={`${alert.flag || ""} ${alert.ip} - ${alert.country} (${alert.severity})`}
                                    className="cursor-pointer hover:scale-125 transition-transform"
                                    onMouseEnter={() => setTooltipContent(`${alert.ip} | ${alert.country}`)}
                                />
                            </Marker>
                        ))}
                    </ZoomableGroup>
                </ComposableMap>
                <Tooltip id="my-tooltip" className="z-50 !bg-slate-900 !text-white !border !border-slate-700 !opacity-100 !rounded-md !px-3 !py-1 !text-xs" />
            </div>

            {/* Legend */}
            <div className="absolute bottom-6 right-6 bg-slate-900/80 backdrop-blur border border-slate-700 p-3 rounded-lg text-xs space-y-2 z-10">
                <div className="flex items-center gap-2"><span className="w-3 h-3 rounded-full bg-emerald-500"></span> Low Risk</div>
                <div className="flex items-center gap-2"><span className="w-3 h-3 rounded-full bg-amber-500"></span> Medium Risk</div>
                <div className="flex items-center gap-2"><span className="w-3 h-3 rounded-full bg-orange-500"></span> High Risk</div>
                <div className="flex items-center gap-2"><span className="w-3 h-3 rounded-full bg-rose-500 animate-pulse"></span> Critical</div>
            </div>
        </div>
    );
};

export default AttackMap;
