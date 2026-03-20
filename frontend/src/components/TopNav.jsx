import React from 'react';
import { Bell, Shield, User, Search } from 'lucide-react';

const TopNav = () => {
    return (
        <nav className="h-16 border-b border-slate-800 bg-[#0b1120]/80 backdrop-blur-md sticky top-0 z-50 flex items-center justify-between px-6">
            <div className="flex items-center gap-3">
                <div className="bg-gradient-to-tr from-blue-600 to-indigo-600 p-2 rounded-lg shadow-lg shadow-blue-500/20">
                    <Shield className="w-5 h-5 text-white" />
                </div>
                <h1 className="text-xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-white to-slate-400">
                    Sentinel<span className="text-blue-500">.AI</span>
                </h1>
            </div>

            <div className="flex items-center gap-6">
                {/* Search Bar - Visual Only */}
                <div className="hidden md:flex items-center gap-2 bg-slate-900/50 px-4 py-2 rounded-full border border-slate-800 focus-within:border-blue-500/50 transition-colors w-64">
                    <Search className="w-4 h-4 text-slate-500" />
                    <input
                        type="text"
                        placeholder="Search logs, IPs, or alerts..."
                        className="bg-transparent border-none outline-none text-sm text-slate-300 placeholder-slate-500 w-full"
                    />
                </div>

                <div className="flex items-center gap-4 border-l border-slate-800 pl-6">
                    <button className="relative p-2 text-slate-400 hover:text-white transition-colors rounded-full hover:bg-slate-800/50">
                        <Bell className="w-5 h-5" />
                        <span className="absolute top-1 right-1 w-2 h-2 bg-red-500 rounded-full animate-pulse"></span>
                    </button>

                    <div className="flex items-center gap-3 pl-2 cursor-pointer hover:opacity-80 transition-opacity">
                        <div className="w-8 h-8 rounded-full bg-gradient-to-tr from-emerald-500 to-teal-500 flex items-center justify-center text-white font-bold text-xs ring-2 ring-slate-900">
                            AD
                        </div>
                        <div className="hidden sm:block text-sm">
                            <p className="text-white font-medium leading-none">Admin User</p>
                            <p className="text-slate-500 text-xs mt-1">System Administrator</p>
                        </div>
                    </div>
                </div>
            </div>
        </nav>
    );
};

export default TopNav;
