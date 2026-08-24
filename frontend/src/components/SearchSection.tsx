import React, { useState } from 'react';
import { Search, User, Sparkles, X } from 'lucide-react';

interface SearchSectionProps {
  onSearch: (query: string) => void;
  isLoading: boolean;
}

export const SearchSection: React.FC<SearchSectionProps> = ({ onSearch, isLoading }) => {
  const [searchTerm, setSearchTerm] = useState('Maria Delgado');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (searchTerm.trim()) {
      onSearch(searchTerm.trim());
    }
  };

  const handleChipClick = (preset: string) => {
    setSearchTerm(preset);
    onSearch(preset);
  };

  const PRESETS = [
    'Maria Delgado',
    'R-10234',
    'James Wilson',
    'Sarah Connor',
    'Robert Chen'
  ];

  return (
    <div className="glass-card rounded-2xl p-6 border border-slate-800 shadow-xl mb-6">
      <form onSubmit={handleSubmit} className="relative">
        <label htmlFor="resident-search-input" className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-2">
          Search Resident Database
        </label>
        
        <div className="relative flex items-center">
          <div className="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none text-slate-400">
            <Search className="w-5 h-5" />
          </div>
          
          <input
            id="resident-search-input"
            type="text"
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            placeholder="Search by resident name (e.g. Maria Delgado), DOB, ID (R-10234), or benefit reference..."
            className="w-full pl-11 pr-28 py-3.5 bg-slate-950/80 border border-slate-700/80 rounded-xl text-slate-100 placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-sky-500/50 focus:border-sky-500 text-sm font-medium transition-all"
          />

          {searchTerm && (
            <button
              type="button"
              onClick={() => setSearchTerm('')}
              className="absolute right-24 text-slate-500 hover:text-slate-300 p-1"
            >
              <X className="w-4 h-4" />
            </button>
          )}

          <button
            type="submit"
            disabled={isLoading || !searchTerm.trim()}
            className="absolute right-2 px-5 py-2 bg-gradient-to-r from-sky-500 to-blue-600 hover:from-sky-400 hover:to-blue-500 text-white font-semibold text-xs rounded-lg transition-all shadow-md shadow-sky-500/20 disabled:opacity-50 disabled:cursor-not-allowed flex items-center space-x-1.5"
          >
            {isLoading ? (
              <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin"></div>
            ) : (
              <>
                <Sparkles className="w-3.5 h-3.5" />
                <span>SEARCH</span>
              </>
            )}
          </button>
        </div>
      </form>

      {/* Query Presets */}
      <div className="mt-3.5 flex flex-wrap items-center gap-2">
        <span className="text-xs text-slate-500 font-medium flex items-center space-x-1">
          <User className="w-3 h-3" />
          <span>Quick Demo Targets:</span>
        </span>
        {PRESETS.map((preset) => (
          <button
            key={preset}
            onClick={() => handleChipClick(preset)}
            className={`text-xs px-2.5 py-1 rounded-md border font-medium transition-all ${
              searchTerm === preset
                ? 'bg-sky-500/20 border-sky-500/50 text-sky-300'
                : 'bg-slate-900/60 border-slate-800 text-slate-400 hover:bg-slate-800 hover:text-slate-200'
            }`}
          >
            {preset}
          </button>
        ))}
      </div>
    </div>
  );
};
