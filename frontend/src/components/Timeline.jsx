import React from 'react';
import { motion } from 'framer-motion';
import { Clock, ShieldAlert, CheckCircle, AlertTriangle } from 'lucide-react';

const events = [
    { id: 1, type: 'critical', message: 'Brute force detected from 192.168.1.45', time: '2 mins ago' },
    { id: 2, type: 'warning', message: 'Unusual login location: Singapore', time: '15 mins ago' },
    { id: 3, type: 'success', message: 'System backup completed successfully', time: '1 hour ago' },
    { id: 4, type: 'info', message: 'New admin session started', time: '2 hours ago' },
];

const Timeline = () => {
    return (
        <div className="bg-slate-900/50 backdrop-blur-xl border border-slate-800 rounded-2xl p-6 h-full">
            <h3 className="text-slate-200 font-bold mb-6 flex items-center gap-2">
                <Clock className="w-4 h-4 text-blue-400" />
                Recent Activity
            </h3>

            <div className="space-y-6 relative before:absolute before:left-2 before:top-2 before:bottom-2 before:w-[2px] before:bg-slate-800">
                {events.map((event, index) => (
                    <motion.div
                        key={event.id}
                        initial={{ opacity: 0, x: -20 }}
                        animate={{ opacity: 1, x: 0 }}
                        transition={{ delay: index * 0.1 }}
                        className="relative pl-8"
                    >
                        {/* Dot Indicator */}
                        <div className={`absolute left-0 top-1 w-4 h-4 rounded-full border-2 border-slate-900 flex items-center justify-center
                            ${event.type === 'critical' ? 'bg-red-500' :
                                event.type === 'warning' ? 'bg-orange-500' :
                                    event.type === 'success' ? 'bg-emerald-500' : 'bg-blue-500'}`}
                        >
                        </div>

                        <div className="bg-slate-800/50 p-3 rounded-lg border border-slate-700/50 hover:border-slate-600 transition-colors">
                            <p className="text-slate-300 text-sm font-medium">{event.message}</p>
                            <span className="text-slate-500 text-xs mt-1 block">{event.time}</span>
                        </div>
                    </motion.div>
                ))}
            </div>
        </div>
    );
};

export default Timeline;
