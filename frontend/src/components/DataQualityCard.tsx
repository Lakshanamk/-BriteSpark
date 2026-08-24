import React from 'react';
import { Gauge, CheckCircle, AlertCircle, Info, PieChart } from 'lucide-react';
import { DataQuality, IdentityMatchResult } from '../types';

interface DataQualityCardProps {
  dataQuality?: DataQuality;
  identityMatch?: IdentityMatchResult;
}

export const DataQualityCard: React.FC<DataQualityCardProps> = ({ dataQuality, identityMatch }) => {
  if (!dataQuality) return null;

  const scorePct = Math.round(dataQuality.overall_confidence * 100);

  let gaugeColor = 'text-emerald-400 border-emerald-500/40 bg-emerald-500/10';
  if (scorePct < 85) gaugeColor = 'text-amber-400 border-amber-500/40 bg-amber-500/10';
  if (scorePct < 65) gaugeColor = 'text-rose-400 border-rose-500/40 bg-rose-500/10';

  return (
    <div className="glass-card rounded-2xl p-6 border border-slate-800 shadow-lg">
      <div className="flex items-center justify-between pb-3 border-b border-slate-800">
        <div className="flex items-center space-x-2">
          <Gauge className="w-5 h-5 text-sky-400" />
          <h3 className="text-sm font-bold text-white uppercase tracking-wider">Data Quality & Trust</h3>
        </div>
        <span className={`text-xs px-2.5 py-0.5 rounded-full font-bold border ${gaugeColor}`}>
          {dataQuality.confidence_tier}
        </span>
      </div>

      <div className="my-4 flex items-center justify-between">
        <div className="flex items-center space-x-4">
          {/* Big Score Number */}
          <div className={`w-20 h-20 rounded-2xl border-2 flex flex-col items-center justify-center ${gaugeColor}`}>
            <span className="text-2xl font-extrabold tracking-tight">{scorePct}%</span>
            <span className="text-[10px] font-semibold tracking-wider uppercase opacity-80">SCORE</span>
          </div>

          <div>
            <h4 className="text-sm font-bold text-slate-200">
              {identityMatch ? `Identity Resolution: ${identityMatch.status.toUpperCase()}` : 'Identity Confidence'}
            </h4>
            <p className="text-xs text-slate-400 mt-0.5">
              {identityMatch ? identityMatch.method : 'Probabilistic weighted resolution'}
            </p>

            {identityMatch?.reasons && identityMatch.reasons.length > 0 && (
              <div className="mt-2 flex flex-wrap gap-1">
                {identityMatch.reasons.map((r, idx) => (
                  <span key={idx} className="text-[11px] px-2 py-0.5 rounded bg-slate-900 border border-slate-800 text-slate-300">
                    ✓ {r}
                  </span>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Breakdown bar */}
      <div className="pt-3 border-t border-slate-800/80">
        <span className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider block mb-2">
          Score Calculation Breakdown
        </span>

        <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 text-xs">
          <div className="p-2 bg-slate-900/60 rounded border border-slate-800 text-center">
            <span className="text-slate-400 block text-[10px]">Identity Match</span>
            <span className="font-bold text-sky-400">{dataQuality.score_breakdown.identity_match || 0} / 40</span>
          </div>
          <div className="p-2 bg-slate-900/60 rounded border border-slate-800 text-center">
            <span className="text-slate-400 block text-[10px]">Source Availability</span>
            <span className="font-bold text-emerald-400">{dataQuality.score_breakdown.source_availability || 0} / 30</span>
          </div>
          <div className="p-2 bg-slate-900/60 rounded border border-slate-800 text-center">
            <span className="text-slate-400 block text-[10px]">Data Freshness</span>
            <span className="font-bold text-amber-400">{dataQuality.score_breakdown.data_freshness || 0} / 15</span>
          </div>
          <div className="p-2 bg-slate-900/60 rounded border border-slate-800 text-center">
            <span className="text-slate-400 block text-[10px]">Field Completeness</span>
            <span className="font-bold text-purple-400">{dataQuality.score_breakdown.field_completeness || 0} / 15</span>
          </div>
        </div>
      </div>
    </div>
  );
};
