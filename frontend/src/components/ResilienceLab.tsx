import React, { useState } from 'react';
import { FlaskConical, X, AlertTriangle, RefreshCcw, Check, Zap, Flame, ShieldAlert } from 'lucide-react';
import { triggerChaosConfig } from '../services/api';

interface ResilienceLabProps {
  isOpen: boolean;
  onClose: () => void;
  onRefreshData: () => void;
}

export const ResilienceLab: React.FC<ResilienceLabProps> = ({ isOpen, onClose, onRefreshData }) => {
  const [resFail, setResFail] = useState(false);
  const [resDups, setResDups] = useState(false);
  const [benFail, setBenFail] = useState(false);
  const [benSlow, setBenSlow] = useState(true);
  const [statusMsg, setStatusMsg] = useState<string | null>(null);
  const [isApplying, setIsApplying] = useState(false);

  if (!isOpen) return null;

  const handleApplyChaos = async (updates: Partial<{
    resFail: boolean;
    resDups: boolean;
    benFail: boolean;
    benSlow: boolean;
    resetCb: boolean;
    clearCache: boolean;
  }>) => {
    setIsApplying(true);
    try {
      const nextResFail = updates.resFail !== undefined ? updates.resFail : resFail;
      const nextResDups = updates.resDups !== undefined ? updates.resDups : resDups;
      const nextBenFail = updates.benFail !== undefined ? updates.benFail : benFail;
      const nextBenSlow = updates.benSlow !== undefined ? updates.benSlow : benSlow;

      if (updates.resFail !== undefined) setResFail(updates.resFail);
      if (updates.resDups !== undefined) setResDups(updates.resDups);
      if (updates.benFail !== undefined) setBenFail(updates.benFail);
      if (updates.benSlow !== undefined) setBenSlow(updates.benSlow);

      await triggerChaosConfig({
        resident_index_failure: nextResFail,
        resident_index_duplicates: nextResDups,
        benefits_register_failure: nextBenFail,
        benefits_register_slow: nextBenSlow,
        reset_circuit_breakers: updates.resetCb,
        clear_cache: updates.clearCache
      });

      setStatusMsg('Resilience Lab state updated successfully!');
      setTimeout(() => setStatusMsg(null), 3000);
      onRefreshData();
    } catch (e: any) {
      setStatusMsg(`Error: ${e.message}`);
    } finally {
      setIsApplying(false);
    }
  };

  return (
    <div className="fixed inset-y-0 right-0 z-50 w-full max-w-md bg-slate-900/95 border-l border-amber-500/30 shadow-2xl backdrop-blur-xl flex flex-col justify-between animate-slide-in">
      
      {/* Header */}
      <div>
        <div className="p-6 border-b border-slate-800 flex items-center justify-between bg-gradient-to-r from-amber-500/10 to-transparent">
          <div className="flex items-center space-x-3">
            <div className="p-2.5 bg-amber-500/20 border border-amber-500/40 rounded-xl text-amber-400">
              <FlaskConical className="w-6 h-6" />
            </div>
            <div>
              <div className="flex items-center space-x-2">
                <h3 className="text-base font-bold text-white tracking-wide">RESILIENCE LAB</h3>
                <span className="text-[10px] px-2 py-0.5 rounded font-mono font-bold bg-amber-500/20 text-amber-300 border border-amber-500/30">
                  DEMO / DEV MODE
                </span>
              </div>
              <p className="text-xs text-slate-400">Simulate system misbehavior & test circuit breakers</p>
            </div>
          </div>

          <button
            onClick={onClose}
            className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition-all"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {statusMsg && (
          <div className="m-4 p-3 bg-sky-500/10 border border-sky-500/30 rounded-xl text-xs text-sky-300 flex items-center space-x-2">
            <Check className="w-4 h-4 text-sky-400 shrink-0" />
            <span>{statusMsg}</span>
          </div>
        )}

        {/* Chaos Controls Matrix */}
        <div className="p-6 space-y-6">

          {/* 1. Benefits Register Chaos */}
          <div className="p-4 bg-slate-950/60 border border-slate-800 rounded-xl space-y-3">
            <div className="flex items-center justify-between">
              <h4 className="text-xs font-bold text-slate-200 uppercase tracking-wider flex items-center space-x-2">
                <Flame className="w-4 h-4 text-amber-400" />
                <span>Benefits Register (XML Port 8082)</span>
              </h4>
              <span className={`text-[10px] font-bold px-2 py-0.5 rounded ${benFail ? 'bg-rose-500/20 text-rose-300' : 'bg-emerald-500/20 text-emerald-300'}`}>
                {benFail ? 'SIMULATING 500' : 'HEALTHY'}
              </span>
            </div>

            <div className="grid grid-cols-2 gap-2">
              <button
                onClick={() => handleApplyChaos({ benFail: !benFail })}
                className={`px-3 py-2 rounded-lg text-xs font-semibold border transition-all flex items-center justify-center space-x-1.5 ${
                  benFail
                    ? 'bg-rose-500/20 border-rose-500/50 text-rose-300'
                    : 'bg-slate-900 border-slate-800 text-slate-400 hover:text-white'
                }`}
              >
                <AlertTriangle className="w-3.5 h-3.5" />
                <span>{benFail ? 'Stop 500 Failure' : 'Simulate 500 Failure'}</span>
              </button>

              <button
                onClick={() => handleApplyChaos({ benSlow: !benSlow })}
                className={`px-3 py-2 rounded-lg text-xs font-semibold border transition-all flex items-center justify-center space-x-1.5 ${
                  benSlow
                    ? 'bg-amber-500/20 border-amber-500/50 text-amber-300'
                    : 'bg-slate-900 border-slate-800 text-slate-400 hover:text-white'
                }`}
              >
                <Zap className="w-3.5 h-3.5" />
                <span>{benSlow ? 'Slow Delay (1.5s ON)' : 'Fast Mode (No Delay)'}</span>
              </button>
            </div>
          </div>

          {/* 2. Resident Index Chaos */}
          <div className="p-4 bg-slate-950/60 border border-slate-800 rounded-xl space-y-3">
            <div className="flex items-center justify-between">
              <h4 className="text-xs font-bold text-slate-200 uppercase tracking-wider flex items-center space-x-2">
                <ShieldAlert className="w-4 h-4 text-sky-400" />
                <span>Resident Index (REST Port 8081)</span>
              </h4>
              <span className={`text-[10px] font-bold px-2 py-0.5 rounded ${resFail ? 'bg-rose-500/20 text-rose-300' : 'bg-emerald-500/20 text-emerald-300'}`}>
                {resFail ? 'SIMULATING 500' : 'HEALTHY'}
              </span>
            </div>

            <div className="grid grid-cols-2 gap-2">
              <button
                onClick={() => handleApplyChaos({ resFail: !resFail })}
                className={`px-3 py-2 rounded-lg text-xs font-semibold border transition-all flex items-center justify-center space-x-1.5 ${
                  resFail
                    ? 'bg-rose-500/20 border-rose-500/50 text-rose-300'
                    : 'bg-slate-900 border-slate-800 text-slate-400 hover:text-white'
                }`}
              >
                <AlertTriangle className="w-3.5 h-3.5" />
                <span>{resFail ? 'Stop Failure' : 'Simulate 500'}</span>
              </button>

              <button
                onClick={() => handleApplyChaos({ resDups: !resDups })}
                className={`px-3 py-2 rounded-lg text-xs font-semibold border transition-all flex items-center justify-center space-x-1.5 ${
                  resDups
                    ? 'bg-sky-500/20 border-sky-500/50 text-sky-300'
                    : 'bg-slate-900 border-slate-800 text-slate-400 hover:text-white'
                }`}
              >
                <RefreshCcw className="w-3.5 h-3.5" />
                <span>{resDups ? 'Duplicates ON' : 'Simulate Duplicates'}</span>
              </button>
            </div>
          </div>

          {/* 3. Circuit Breaker & Cache Maintenance */}
          <div className="p-4 bg-slate-950/60 border border-slate-800 rounded-xl space-y-3">
            <h4 className="text-xs font-bold text-slate-200 uppercase tracking-wider">
              System Maintenance Actions
            </h4>

            <div className="grid grid-cols-2 gap-2">
              <button
                onClick={() => handleApplyChaos({ resetCb: true })}
                className="px-3 py-2.5 bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 rounded-lg text-xs font-semibold transition-all flex items-center justify-center space-x-1.5"
              >
                <RefreshCcw className="w-3.5 h-3.5 text-emerald-400" />
                <span>Reset Circuit Breakers</span>
              </button>

              <button
                onClick={() => handleApplyChaos({ clearCache: true })}
                className="px-3 py-2.5 bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 rounded-lg text-xs font-semibold transition-all flex items-center justify-center space-x-1.5"
              >
                <RefreshCcw className="w-3.5 h-3.5 text-sky-400" />
                <span>Purge Smart Cache</span>
              </button>
            </div>
          </div>

        </div>
      </div>

      {/* Footer */}
      <div className="p-6 border-t border-slate-800 bg-slate-950/80 text-xs text-slate-400 space-y-2">
        <p className="text-amber-300 font-semibold">
          ★ DAY 2 SURPRISE CHALLENGE ACTIVE:
        </p>
        <p>
          Benefits Register is permanently set to <strong>40% failure rate</strong> (`--failure-rate 0.40`). The system autonomously manages retries, singleflight request coalescing, circuit breaking, stale cache fallback, and background recovery.
        </p>
      </div>

    </div>
  );
};
