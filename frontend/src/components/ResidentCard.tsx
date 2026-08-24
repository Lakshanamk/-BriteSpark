import React from 'react';
import { UserCheck, MapPin, Phone, Calendar, Tag, Database, HelpCircle } from 'lucide-react';
import { ResidentRecord, SourceDetail } from '../types';

interface ResidentCardProps {
  resident?: ResidentRecord;
  sourceStatus: SourceDetail;
  onOpenLineage: () => void;
}

export const ResidentCard: React.FC<ResidentCardProps> = ({ resident, sourceStatus, onOpenLineage }) => {
  if (!resident) {
    return (
      <div className="glass-card rounded-2xl p-6 border border-slate-800 flex flex-col items-center justify-center min-h-[220px] text-center">
        <UserCheck className="w-10 h-10 text-slate-600 mb-2" />
        <p className="text-sm font-semibold text-slate-400">No Resident Record Loaded</p>
        <p className="text-xs text-slate-500 max-w-xs mt-1">Search for a resident to display unified demographic profile.</p>
      </div>
    );
  }

  const isAvailable = sourceStatus.status === 'available';

  return (
    <div className="glass-card rounded-2xl p-6 border border-slate-800 shadow-lg relative overflow-hidden">
      {/* Background Accent */}
      <div className="absolute top-0 right-0 w-32 h-32 bg-sky-500/5 rounded-full blur-2xl pointer-events-none"></div>

      {/* Header */}
      <div className="flex items-start justify-between pb-4 border-b border-slate-800">
        <div>
          <div className="flex items-center space-x-2">
            <h2 className="text-lg font-bold text-white tracking-wide">
              {resident.first_name} {resident.last_name}
            </h2>
            <span className="text-xs font-mono px-2 py-0.5 rounded bg-slate-800 text-sky-400 font-semibold border border-slate-700">
              {resident.id}
            </span>
          </div>
          <p className="text-xs text-slate-400 mt-0.5 flex items-center space-x-1">
            <Database className="w-3 h-3 text-sky-400" />
            <span>Canonical Resident Index Record</span>
          </p>
        </div>

        {/* Program Status Badge */}
        <div className="flex flex-col items-end">
          <span className={`text-xs px-2.5 py-1 rounded-full font-semibold border flex items-center space-x-1.5 ${
            resident.program_status === 'Active'
              ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/30'
              : 'bg-amber-500/10 text-amber-400 border-amber-500/30'
          }`}>
            <span className={`w-1.5 h-1.5 rounded-full ${resident.program_status === 'Active' ? 'bg-emerald-400' : 'bg-amber-400'}`}></span>
            <span>{resident.program_status || 'Active'}</span>
          </span>
        </div>
      </div>

      {/* Grid Fields */}
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 my-5 text-sm">
        
        {/* DOB */}
        <div className="flex items-start space-x-2.5">
          <div className="p-2 bg-slate-900 rounded-lg text-slate-400 border border-slate-800">
            <Calendar className="w-4 h-4 text-sky-400" />
          </div>
          <div>
            <span className="text-xs text-slate-400 font-medium block">Date of Birth</span>
            <span className="font-semibold text-slate-200">{resident.date_of_birth}</span>
          </div>
        </div>

        {/* Phone */}
        <div className="flex items-start space-x-2.5">
          <div className="p-2 bg-slate-900 rounded-lg text-slate-400 border border-slate-800">
            <Phone className="w-4 h-4 text-sky-400" />
          </div>
          <div>
            <span className="text-xs text-slate-400 font-medium block">Phone Contact</span>
            <span className="font-semibold text-slate-200">{resident.phone || 'N/A'}</span>
          </div>
        </div>

        {/* Address */}
        <div className="flex items-start space-x-2.5 sm:col-span-2">
          <div className="p-2 bg-slate-900 rounded-lg text-slate-400 border border-slate-800">
            <MapPin className="w-4 h-4 text-sky-400" />
          </div>
          <div>
            <span className="text-xs text-slate-400 font-medium block">Address</span>
            <span className="font-semibold text-slate-200">
              {resident.address ? `${resident.address.line}, ${resident.address.city}` : 'No address recorded'}
            </span>
          </div>
        </div>

      </div>

      {/* Footer controls */}
      <div className="pt-3 border-t border-slate-800/80 flex items-center justify-between">
        <div className="flex items-center space-x-2 text-xs text-slate-400">
          <span className="w-2 h-2 rounded-full bg-emerald-400"></span>
          <span>Source: Resident Index (Port 8081 REST)</span>
        </div>

        <button
          onClick={onOpenLineage}
          className="text-xs text-sky-400 hover:text-sky-300 font-medium flex items-center space-x-1 hover:underline"
        >
          <HelpCircle className="w-3.5 h-3.5" />
          <span>Why do we know this?</span>
        </button>
      </div>
    </div>
  );
};
