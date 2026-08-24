import React from 'react';
import { Activity, Server, Zap, Shield, Database } from 'lucide-react';
import { SystemHealthReport } from '../types';

interface SourceHealthCardProps {
  health?: SystemHealthReport;
}

export const SourceHealthCard: React.FC<SourceHealthCardProps> = ({ health }) => {
  const resHealth = health?.sources.resident_index;
  const benHealth = health?.sources.benefits_register;

  return (
    <div className="glass-card rounded-2xl p-6 border border-slate-800 shadow-lg">
      <div className="flex items-center justify-between pb-3 border-b border-slate-800">
        <div className="flex items-center space-x-2">
          <Activity className="w-5 h-5 text-sky-400" />
          <h3 className="text-sm font-bold text-white uppercase tracking-wider">Source Health Intelligence</h3>
        </div>
        <span className="text-xs text-slate-400">Live Telemetry</span>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 my-4">
        
        {/* Resident Index Card */}
        <div className="p-4 bg-slate-900/60 border border-slate-800 rounded-xl">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-2">
              <Database className="w-4 h-4 text-sky-400" />
              <span className="text-xs font-bold text-slate-200 uppercase">Resident Index</span>
            </div>
            <span className={`text-[10px] px-2 py-0.5 rounded font-bold ${
              resHealth?.status === 'healthy' ? 'bg-emerald-500/20 text-emerald-300' : 'bg-rose-500/20 text-rose-300'
            }`}>
              {resHealth?.status.toUpperCase() || 'UNKNOWN'}
            </span>
          </div>

          <div className="mt-3 grid grid-cols-2 gap-2 text-xs">
            <div>
              <span className="text-slate-400 block text-[10px]">Latency</span>
              <span className="font-mono font-bold text-slate-200">{resHealth?.latency_ms || 0} ms</span>
            </div>
            <div>
              <span className="text-slate-400 block text-[10px]">Circuit</span>
              <span className="font-mono font-bold text-emerald-400">{resHealth?.circuit_state || 'CLOSED'}</span>
            </div>
          </div>
        </div>

        {/* Benefits Register Card */}
        <div className="p-4 bg-slate-900/60 border border-slate-800 rounded-xl">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-2">
              <Server className="w-4 h-4 text-indigo-400" />
              <span className="text-xs font-bold text-slate-200 uppercase">Benefits Register (40% Fail)</span>
            </div>
            <span className={`text-[10px] px-2 py-0.5 rounded font-bold ${
              benHealth?.status === 'healthy' ? 'bg-emerald-500/20 text-emerald-300' : 'bg-amber-500/20 text-amber-300'
            }`}>
              {benHealth?.status.toUpperCase() || 'UNKNOWN'}
            </span>
          </div>

          <div className="mt-3 grid grid-cols-2 gap-2 text-xs">
            <div>
              <span className="text-slate-400 block text-[10px]">Observed Fail Rate</span>
              <span className="font-mono font-bold text-amber-400">{benHealth?.observed_failure_rate ?? 0}%</span>
            </div>
            <div>
              <span className="text-slate-400 block text-[10px]">Circuit</span>
              <span className={`font-mono font-bold ${
                benHealth?.circuit_state === 'OPEN' ? 'text-rose-400' : 'text-emerald-400'
              }`}>
                {benHealth?.circuit_state || 'CLOSED'}
              </span>
            </div>
            <div>
              <span className="text-slate-400 block text-[10px]">Total Retries</span>
              <span className="font-mono font-bold text-slate-200">{benHealth?.retries_count ?? 0}</span>
            </div>
            <div>
              <span className="text-slate-400 block text-[10px]">Singleflight Coalesced</span>
              <span className="font-mono font-bold text-sky-400">{health?.singleflight?.coalesced_requests_count ?? 0}</span>
            </div>
          </div>
        </div>

      </div>

      {/* Cache & Telemetry Summary */}
      {health?.cache && (
        <div className="pt-3 border-t border-slate-800/80 flex flex-wrap items-center justify-between gap-2 text-xs text-slate-400">
          <span>Smart Cache: <strong className="text-slate-200">{health.cache.total_entries} entries</strong></span>
          <div className="flex space-x-3">
            <span className="text-emerald-400 font-semibold">Fresh: {health.cache.fresh}</span>
            <span className="text-amber-400 font-semibold">Stale: {health.cache.stale}</span>
            <span className="text-sky-400 font-semibold">Served Fallbacks: {health.cache.stale_fallbacks_served ?? 0}</span>
          </div>
        </div>
      )}
    </div>
  );
};
