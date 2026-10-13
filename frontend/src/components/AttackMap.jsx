import React, { useState } from "react";
import { ComposableMap, Geographies, Geography, Marker, Line, ZoomableGroup } from "react-simple-maps";
import { Tooltip } from "react-tooltip";
import { motion, useReducedMotion } from "framer-motion";
import { Globe, Shield } from "lucide-react";

const geoUrl = "https://cdn.jsdelivr.net/npm/world-atlas@2/countries-110m.json";

// Protected Cloud Region Datacenter: US-East (Northern Virginia: [-77.0469, 38.9072])
const PROTECTED_REGION = {
  name: "US-East (Primary Cloud VPC)",
  coordinates: [-77.0469, 38.9072]
};

const severityColor = {
  LOW: "#10b981",
  MEDIUM: "#f59e0b",
  HIGH: "#f97316",
  CRITICAL: "#f43f5e"
};

export default function AttackMap({ alerts = [] }) {
  const reducedMotion = useReducedMotion();
  const [zoom, setZoom] = useState(1);

  // Filter alerts that have coordinates
  const validAlerts = alerts.filter(
    (a) => a.lat && a.lon && (a.lat !== 0 || a.lon !== 0)
  );

  return (
    <div className="bg-[#0d1527] border border-slate-800 rounded-2xl p-4 h-full flex flex-col relative overflow-hidden shadow-lg">
      <div className="flex items-center justify-between z-10 mb-2">
        <div className="flex items-center gap-2">
          <Globe className="w-4 h-4 text-sky-400" />
          <h3 className="text-sm font-bold text-white">Global Threat Ingress & Great-Circle Vector Map</h3>
        </div>

        <div className="flex items-center gap-2 text-xs text-slate-400 font-mono">
          <span className="w-2 h-2 rounded-full bg-rose-500 animate-pulse" />
          <span>Active Origin Vectors: {validAlerts.length}</span>
        </div>
      </div>

      <div className="flex-1 w-full h-full relative cursor-grab active:cursor-grabbing">
        {/* Faint radar sweep overlay */}
        {!reducedMotion && (
          <div
            className="absolute inset-0 pointer-events-none opacity-15 overflow-hidden z-10"
            style={{
              background: "conic-gradient(from 0deg at 50% 50%, rgba(56, 189, 248, 0.4) 0deg, transparent 60deg, transparent 360deg)",
              animation: "spin 8s linear infinite"
            }}
          />
        )}

        <ComposableMap projection="geoMercator" projectionConfig={{ scale: 110 }}>
          <ZoomableGroup center={[0, 25]} zoom={zoom} onMoveEnd={({ zoom: newZoom }) => setZoom(newZoom)}>
            <Geographies geography={geoUrl}>
              {({ geographies }) =>
                geographies.map((geo) => (
                  <Geography
                    key={geo.rsmKey}
                    geography={geo}
                    fill="#15213b"
                    stroke="#0b1220"
                    strokeWidth={0.5}
                    style={{
                      default: { outline: "none" },
                      hover: { fill: "#1e2e4f", outline: "none" },
                      pressed: { fill: "#2a3e6a", outline: "none" }
                    }}
                  />
                ))
              }
            </Geographies>

            {/* Great-Circle Attack Arcs connecting attacker to protected region */}
            {validAlerts.map((alert, idx) => {
              const strokeColor = severityColor[alert.severity] || severityColor.LOW;
              return (
                <Line
                  key={`line-${alert._id || idx}`}
                  from={[alert.lon, alert.lat]}
                  to={PROTECTED_REGION.coordinates}
                  stroke={strokeColor}
                  strokeWidth={1.5}
                  strokeDasharray="4 4"
                  className="opacity-75"
                />
              );
            })}

            {/* Target Datacenter Marker with arrival ripple */}
            <Marker coordinates={PROTECTED_REGION.coordinates}>
              <circle r={7 / zoom} fill="#0284c7" stroke="#38bdf8" strokeWidth={2} />
              {!reducedMotion && (
                <circle
                  r={14 / zoom}
                  fill="none"
                  stroke="#38bdf8"
                  strokeWidth={1.5}
                  className="animate-ping"
                />
              )}
            </Marker>

            {/* Attacker Origin Markers */}
            {validAlerts.map((alert, idx) => {
              const col = severityColor[alert.severity] || severityColor.LOW;
              const radius = Math.max(3, 5 / zoom);

              return (
                <Marker key={`marker-${alert._id || idx}`} coordinates={[alert.lon, alert.lat]}>
                  {alert.severity === "CRITICAL" && !reducedMotion && (
                    <circle
                      r={radius * 2.5}
                      fill="none"
                      stroke={col}
                      strokeWidth={1}
                      className="animate-ping opacity-75"
                    />
                  )}
                  <circle
                    r={radius}
                    fill={col}
                    stroke="#ffffff"
                    strokeWidth={1}
                    data-tooltip-id="map-tooltip"
                    data-tooltip-content={`${alert.flag || ""} ${alert.ip} - ${alert.country} (${alert.severity}, Risk: ${alert.risk_score || 0})`}
                    className="cursor-pointer hover:scale-150 transition-transform"
                  />
                </Marker>
              );
            })}
          </ZoomableGroup>
        </ComposableMap>

        <Tooltip
          id="map-tooltip"
          className="z-50 !bg-slate-900 !text-white !border !border-slate-700 !rounded-lg !px-3 !py-1.5 !text-xs !font-mono !shadow-xl"
        />
      </div>

      {/* Legend */}
      <div className="absolute bottom-4 right-4 bg-slate-900/90 backdrop-blur border border-slate-800 p-2.5 rounded-xl text-[11px] font-mono space-y-1.5 z-20">
        <div className="flex items-center gap-2">
          <span className="w-2.5 h-2.5 rounded-full bg-sky-400" />
          <span>Protected VPC Region</span>
        </div>
        <div className="flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-emerald-500" />
          <span>Low Risk</span>
        </div>
        <div className="flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-amber-500" />
          <span>Medium Risk</span>
        </div>
        <div className="flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-rose-500 animate-pulse" />
          <span>Critical Threat Vector</span>
        </div>
      </div>
    </div>
  );
}
