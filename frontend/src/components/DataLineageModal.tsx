import React from 'react';
import { X, HelpCircle, Database, CheckCircle, Clock, ShieldCheck } from 'lucide-react';
import { DataLineageField } from '../types';

interface DataLineageModalProps {
  isOpen: boolean;
  onClose: () => void;
  lineage: Record<string, DataLineageField>;
}

export const DataLineageModal: React.FC<DataLineageModalProps> = ({ isOpen, onClose, lineage }) => {
  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-sm animate-fade-in">
      <div className="glass-card rounded-2xl w-full max-w-2xl border border-slate-700 shadow-2xl overflow-hidden">
        
        {/* Modal Header */}
        <div className="px-6 py-4 border-b border-slate-800 flex items-center justify-between bg-slate-900/80">
          <div className="flex items-center space-x-2.5">
            <div className="p-2 bg-sky-500/10 border border-sky-500/30 rounded-lg text-sky-400">
              <HelpCircle className="w-5 h-5" />
            </div>
            <div>
              <h3 className="text-base font-bold text-white tracking-wide">Explainable Data Lineage</h3>
              <p className="text-xs text-slate-400">Field-level provenance, source attribution & freshness</p>
            </div>
          </div>
          
          <button
            onClick={onClose}
            className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition-all"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Modal Content Table */}
        <div className="p-6 max-h-[70vh] overflow-y-auto">
          <div className="space-y-3">
            {Object.entries(lineage).map(([fieldName, item]) => (
              <div key={fieldName} className="p-3.5 bg-slate-900/60 border border-slate-800 rounded-xl flex items-center justify-between text-xs">
                <div className="space-y-1">
                  <span className="font-semibold text-slate-300 uppercase tracking-wider text-[10px] block text-sky-400">
                    Field: {fieldName.replace(/_/g, ' ')}
                  </span>
                  <div className="text-sm font-bold text-white">
                    {typeof item.value === 'object' ? JSON.stringify(item.value) : String(item.value)}
                  </div>
                </div>

                <div className="text-right space-y-1">
                  <div className="flex items-center space-x-1.5 justify-end">
                    <Database className="w-3.5 h-3.5 text-indigo-400" />
                    <span className="font-semibold text-slate-200">{item.source}</span>
                  </div>
                  <div className="flex items-center space-x-2 justify-end text-[11px] text-slate-400">
                    <span className={`px-2 py-0.5 rounded font-medium ${
                      item.status === 'Fresh' ? 'bg-emerald-500/10 text-emerald-400' : 'bg-amber-500/10 text-amber-400'
                    }`}>
                      {item.status}
                    </span>
                    <span>Retrieved: {item.retrieved_at.substring(11, 19)}</span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Modal Footer */}
        <div className="px-6 py-3.5 border-t border-slate-800 bg-slate-900/50 flex items-center justify-between text-xs text-slate-400">
          <span>Every field is dynamically verified against source systems.</span>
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
