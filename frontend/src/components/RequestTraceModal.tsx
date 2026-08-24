import React from 'react';
import { X, Activity, Clock, ArrowRight, CheckCircle2, AlertCircle } from 'lucide-react';
import { TraceStep } from '../types';

interface RequestTraceModalProps {
  isOpen: boolean;
  onClose: () => void;
  trace: TraceStep[];
}

export const RequestTraceModal: React.FC<RequestTraceModalProps> = ({ isOpen, onClose, trace }) => {
  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-sm animate-fade-in">
      <div className="glass-card rounded-2xl w-full max-w-2xl border border-slate-700 shadow-2xl overflow-hidden">
        
        {/* Modal Header */}
        <div className="px-6 py-4 border-b border-slate-800 flex items-center justify-between bg-slate-900/80">
          <div className="flex items-center space-x-2.5">
            <div className="p-2 bg-emerald-500/10 border border-emerald-500/30 rounded-lg text-emerald-400">
              <Activity className="w-5 h-5" />
            </div>
            <div>
              <h3 className="text-base font-bold text-white tracking-wide">Incident Execution Trace</h3>
              <p className="text-xs text-slate-400">Step-by-step backend orchestration timeline & latency breakdown</p>
            </div>
          </div>
          
          <button
            onClick={onClose}
            className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition-all"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Timeline Log */}
        <div className="p-6 max-h-[70vh] overflow-y-auto space-y-3 font-mono text-xs">
          {trace.map((step, idx) => {
            const isError = step.step.includes('Error') || step.step.includes('OPEN');
            const isSuccess = step.step.includes('Success') || step.step.includes('Ready');

            return (
              <div key={idx} className="flex items-start space-x-3 p-3 bg-slate-900/60 border border-slate-800/80 rounded-xl relative">
                <span className="text-slate-500 text-[11px] shrink-0 pt-0.5">{step.timestamp}</span>

                <div className="shrink-0 mt-0.5">
                  {isError ? (
                    <AlertCircle className="w-4 h-4 text-rose-400" />
                  ) : isSuccess ? (
                    <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                  ) : (
                    <ArrowRight className="w-4 h-4 text-sky-400" />
                  )}
                </div>

                <div className="flex-1">
                  <div className="flex items-center justify-between">
                    <span className={`font-bold ${isError ? 'text-rose-300' : isSuccess ? 'text-emerald-300' : 'text-slate-200'}`}>
                      {step.step}
                    </span>
                    {step.duration_ms !== undefined && (
                      <span className="text-slate-400 text-[10px] bg-slate-950 px-2 py-0.5 rounded border border-slate-800">
                        {step.duration_ms} ms
                      </span>
                    )}
                  </div>
                  <p className="text-slate-400 mt-1 font-sans text-xs">{step.detail}</p>
                </div>
              </div>
            );
          })}
        </div>

        {/* Modal Footer */}
        <div className="px-6 py-3.5 border-t border-slate-800 bg-slate-900/50 flex items-center justify-between text-xs text-slate-400">
          <span>Backend request tracer captured {trace.length} orchestration events.</span>
          <button
            onClick={onClose}
            className="px-4 py-1.5 bg-slate-800 hover:bg-slate-700 text-white font-semibold rounded-lg transition-all"
          >
            Close
          </button>
        </div>

      </div>
    </div>
  );
};
