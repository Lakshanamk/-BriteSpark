import React from 'react';
import { Award, AlertTriangle, Clock, RefreshCw, FileText, CheckCircle2 } from 'lucide-react';
import { BenefitRecord, SourceDetail } from '../types';

interface BenefitsCardProps {
  benefits?: BenefitRecord;
  sourceStatus: SourceDetail;
}

export const BenefitsCard: React.FC<BenefitsCardProps> = ({ benefits, sourceStatus }) => {
  const isAvailable = sourceStatus.status === 'available';
  const isDegraded = sourceStatus.status === 'degraded' || sourceStatus.stale;
  const isUnavailable = sourceStatus.status === 'unavailable';

  return (
    <div className="glass-card rounded-2xl p-6 border border-slate-800 shadow-lg relative overflow-hidden">
      {/* Header */}
      <div className="flex items-center justify-between pb-4 border-b border-slate-800">
        <div className="flex items-center space-x-2.5">
          <div className="p-2 bg-indigo-500/10 border border-indigo-500/30 rounded-xl text-indigo-400">
            <Award className="w-5 h-5" />
          </div>
            <div>
              <h3 className="text-base font-bold text-white tracking-wide flex items-center space-x-2">
                <span>Benefits Register</span>
                <span className="text-[10px] px-1.5 py-0.5 rounded font-mono bg-amber-500/20 text-amber-300 border border-amber-500/30">
                  40% FAIL
                </span>
              </h3>
              <p className="text-xs text-slate-400">Legacy XML Service (Port 8082)</p>
            </div>
          </div>

        {/* Source Health Badge */}
        <div>
          {isAvailable && (
            <span className="text-xs px-2.5 py-1 rounded-full font-semibold bg-emerald-500/10 text-emerald-400 border border-emerald-500/30 flex items-center space-x-1">
              <CheckCircle2 className="w-3 h-3" />
              <span>HEALTHY</span>
            </span>
          )}
          {isDegraded && (
            <span className="text-xs px-2.5 py-1 rounded-full font-semibold bg-amber-500/10 text-amber-400 border border-amber-500/30 flex items-center space-x-1 animate-pulse">
              <Clock className="w-3 h-3" />
              <span>STALE CACHE</span>
            </span>
          )}
          {isUnavailable && (
            <span className="text-xs px-2.5 py-1 rounded-full font-semibold bg-rose-500/10 text-rose-400 border border-rose-500/30 flex items-center space-x-1">
              <AlertTriangle className="w-3 h-3" />
              <span>UNAVAILABLE (40% FAIL)</span>
            </span>
          )}
        </div>
      </div>

      {/* Content Body */}
      <div className="my-5">
        {/* Case 1: Source Unavailable */}
        {isUnavailable && (
          <div className="p-4 bg-rose-500/10 border border-rose-500/30 rounded-xl">
            <div className="flex items-start space-x-3">
              <AlertTriangle className="w-5 h-5 text-rose-400 shrink-0 mt-0.5" />
              <div>
                <h4 className="text-sm font-bold text-rose-300">Benefits Register Temporarily Unavailable</h4>
                <p className="text-xs text-slate-300 mt-1">
                  The 40% unreliable XML service failed after 3 bounded retries (Error: <span className="font-mono text-rose-400">{sourceStatus.error || 'Timeout after retries'}</span>).
                </p>
                <div className="mt-2.5 p-2 bg-slate-950/60 rounded border border-rose-500/20 text-xs text-rose-300 font-medium">
                  <strong>Resilience Policy:</strong> System degraded gracefully. Resident demographic view remains fully usable. Automatic background revalidation is in progress.
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Case 2: Stale Cache Fallback */}
        {isDegraded && benefits && (
          <div className="mb-4 p-3 bg-amber-500/10 border border-amber-500/30 rounded-xl flex items-center space-x-2.5 text-xs text-amber-300">
            <RefreshCw className="w-4 h-4 text-amber-400 shrink-0 animate-spin" />
            <div>
              <strong>STALE DATA:</strong> Benefits Register source hit 40% failure condition. Serving last known record from smart cache. Automatic background refresh scheduled.
            </div>
          </div>
        )}

        {/* Case 3: Benefits Data Available */}
        {benefits && (
          <div className="space-y-3">
            <div className="flex items-center justify-between p-3 bg-slate-900/60 border border-slate-800 rounded-xl">
              <div>
                <span className="text-xs text-slate-400 font-medium block">Benefit Reference</span>
                <span className="text-sm font-mono font-bold text-indigo-400">{benefits.reference}</span>
              </div>
              <div className="text-right">
                <span className="text-xs text-slate-400 font-medium block">Plan Code</span>
                <span className="text-sm font-bold text-white px-2 py-0.5 rounded bg-indigo-500/20 border border-indigo-500/30">
                  {benefits.benefit_code}
                </span>
              </div>
            </div>

            <div className="grid grid-cols-2 gap-3 text-xs">
              <div className="p-3 bg-slate-900/40 border border-slate-800 rounded-xl">
                <span className="text-slate-400 block font-medium">Plan Name</span>
                <span className="text-slate-200 font-semibold mt-0.5 block">{benefits.benefit_name || 'N/A'}</span>
              </div>
              <div className="p-3 bg-slate-900/40 border border-slate-800 rounded-xl">
                <span className="text-slate-400 block font-medium">Review Due Date</span>
                <span className="text-slate-200 font-semibold mt-0.5 block">{benefits.review_due || 'N/A'}</span>
              </div>
            </div>

            {benefits.monthly_amount && (
              <div className="p-3 bg-slate-900/40 border border-slate-800 rounded-xl flex items-center justify-between text-xs">
                <span className="text-slate-400 font-medium">Monthly Allocation</span>
                <span className="text-emerald-400 font-bold text-sm">${benefits.monthly_amount}</span>
              </div>
            )}
          </div>
        )}

        {/* Case 4: Healthy Source, No Benefits Found */}
        {isAvailable && !benefits && (
          <div className="p-4 bg-slate-900/40 border border-slate-800 rounded-xl text-center">
            <FileText className="w-8 h-8 text-slate-600 mx-auto mb-1.5" />
            <p className="text-sm font-semibold text-slate-300">No Active Benefit Record</p>
            <p className="text-xs text-slate-400 mt-1">Source system queried successfully. No benefit file associated with this resident.</p>
          </div>
        )}
      </div>

      {/* Footer */}
      <div className="pt-3 border-t border-slate-800/80 text-xs text-slate-400 flex items-center justify-between">
        <span>Latency: <strong className="text-slate-300">{sourceStatus.latency_ms ? `${sourceStatus.latency_ms} ms` : 'N/A'}</strong></span>
        <span>Circuit: <strong className="text-slate-300">{sourceStatus.circuit_state || 'CLOSED'}</strong></span>
      </div>
    </div>
  );
};
