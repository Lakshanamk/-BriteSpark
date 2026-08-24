import React from 'react';
import { ShieldCheck, Activity, FlaskConical, Server } from 'lucide-react';
import { SystemHealthReport } from '../types';

interface HeaderProps {
  health?: SystemHealthReport;
  onToggleChaos: () => void;
  isChaosOpen: boolean;
}

export const Header: React.FC<HeaderProps> = ({ health, onToggleChaos, isChaosOpen }) => {
  const isHealthy = health?.overall === 'healthy';

  return (
    <header className="border-b border-slate-800 bg-slate-900/80 backdrop-blur-md sticky top-0 z-30">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-3.5 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        
        {/* Title & Tagline */}
        <div className="flex items-center space-x-3">
          <div className="p-2.5 bg-sky-500/10 border border-sky-500/30 rounded-xl text-sky-400">
            <ShieldCheck className="w-7 h-7" />
          </div>
          <div>
            <div className="flex flex-wrap items-center gap-2">
              <h1 className="text-xl font-bold tracking-tight text-white uppercase">No Wrong Door</h1>
              <span className="text-[10px] px-2 py-0.5 rounded-full font-mono font-bold bg-amber-500/20 text-amber-300 border border-amber-500/30">
                DAY 2: 40% UNRELIABLE SOURCE ACTIVE
              </span>
            </div>
            <p className="text-xs text-slate-400 font-medium">
              One resident. One view. Even when systems fail.
            </p>
          </div>
        </div>

        {/* Action Controls */}
        <div className="flex items-center space-x-3 w-full sm:w-auto justify-between sm:justify-end">
          
          {/* Health Status Indicator */}
          <div className="flex items-center space-x-2 px-3 py-1.5 rounded-lg bg-slate-950/60 border border-slate-800">
            <Server className="w-4 h-4 text-slate-400" />
            <span className="text-xs font-medium text-slate-400">SYSTEM HEALTH:</span>
            <div className="flex items-center space-x-1.5">
              <span className={`w-2.5 h-2.5 rounded-full ${isHealthy ? 'bg-emerald-500 pulse-glow-green animate-pulse' : 'bg-amber-500 pulse-glow-amber'}`}></span>
              <span className={`text-xs font-semibold uppercase ${isHealthy ? 'text-emerald-400' : 'text-amber-400'}`}>
                {health?.overall || 'CHECKING...'}
              </span>
            </div>
          </div>

          {/* Resilience Lab Toggle Button */}
          <button
            onClick={onToggleChaos}
            className={`flex items-center space-x-2 px-3.5 py-1.5 rounded-lg text-xs font-semibold transition-all border ${
              isChaosOpen
                ? 'bg-amber-500/20 text-amber-300 border-amber-500/40 shadow-lg shadow-amber-500/10'
                : 'bg-slate-800 hover:bg-slate-700 text-slate-200 border-slate-700 hover:border-slate-600'
            }`}
          >
            <FlaskConical className="w-4 h-4 text-amber-400" />
            <span>RESILIENCE LAB</span>
          </button>
        </div>

      </div>
    </header>
  );
};
