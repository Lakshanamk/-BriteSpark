import React, { useState, useEffect, useCallback } from 'react';
import { Header } from './components/Header';
import { SearchSection } from './components/SearchSection';
import { ResidentCard } from './components/ResidentCard';
import { BenefitsCard } from './components/BenefitsCard';
import { DataQualityCard } from './components/DataQualityCard';
import { SourceHealthCard } from './components/SourceHealthCard';
import { DataLineageModal } from './components/DataLineageModal';
import { RequestTraceModal } from './components/RequestTraceModal';
import { ResilienceLab } from './components/ResilienceLab';
import { fetchUnifiedResident, fetchSystemHealth, searchResidents } from './services/api';
import { UnifiedResidentResponse, SystemHealthReport } from './types';
import { HelpCircle, Activity, Play, AlertTriangle, ShieldCheck, Database, RefreshCw } from 'lucide-react';

export const App: React.FC = () => {
  const [query, setQuery] = useState('Maria Delgado');
  const [data, setData] = useState<UnifiedResidentResponse | null>(null);
  const [health, setHealth] = useState<SystemHealthReport | undefined>(undefined);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Modals
  const [isLineageOpen, setIsLineageOpen] = useState(false);
  const [isTraceOpen, setIsTraceOpen] = useState(false);
  const [isChaosOpen, setIsChaosOpen] = useState(false);

  const loadHealth = useCallback(async () => {
    try {
      const h = await fetchSystemHealth();
      setHealth(h);
    } catch (e) {
      console.error('Failed to load system health:', e);
    }
  }, []);

  const handleSearch = useCallback(async (searchQuery: string) => {
    setIsLoading(true);
    setError(null);
    setQuery(searchQuery);

    try {
      // First try as direct resident ID or search query
      if (searchQuery.startsWith('R-')) {
        const result = await fetchUnifiedResident(searchQuery);
        setData(result);
      } else {
        const searchResp = await searchResidents(searchQuery);
        if (searchResp.results && searchResp.results.length > 0) {
          // Fetch unified record for the first matched resident
          const firstResId = searchResp.results[0].resident.id;
          const unifiedResult = await fetchUnifiedResident(firstResId);
          setData(unifiedResult);
        } else {
          // Try fetching directly in case it's a full name
          const result = await fetchUnifiedResident(searchQuery);
          setData(result);
        }
      }
    } catch (err: any) {
      setError(err.message || 'Failed to fetch resident data');
    } finally {
      setIsLoading(false);
      loadHealth();
    }
  }, [loadHealth]);

  useEffect(() => {
    handleSearch('Maria Delgado');
    const interval = setInterval(loadHealth, 5000);
    return () => clearInterval(interval);
  }, [handleSearch, loadHealth]);

  return (
    <div className="min-h-screen flex flex-col bg-slate-950 text-slate-100 selection:bg-sky-500 selection:text-white">
      {/* Top Navigation */}
      <Header
        health={health}
        onToggleChaos={() => setIsChaosOpen(!isChaosOpen)}
        isChaosOpen={isChaosOpen}
      />

      {/* Main Content Area */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-8">
        
        {/* Search Component */}
        <SearchSection onSearch={handleSearch} isLoading={isLoading} />

        {/* Global Error Notice */}
        {error && (
          <div className="mb-6 p-4 bg-rose-500/10 border border-rose-500/30 rounded-2xl flex items-center justify-between text-xs text-rose-300">
            <div className="flex items-center space-x-2">
              <AlertTriangle className="w-4 h-4 text-rose-400 shrink-0" />
              <span>{error}</span>
            </div>
            <button
              onClick={() => handleSearch(query)}
              className="px-3 py-1 bg-rose-500/20 hover:bg-rose-500/30 text-rose-200 rounded font-semibold transition-all"
            >
              Retry
            </button>
          </div>
        )}

        {/* Demo Fast-Track Bar */}
        <div className="mb-6 p-3 bg-slate-900/60 border border-slate-800 rounded-xl flex flex-wrap items-center justify-between gap-3 text-xs">
          <div className="flex items-center space-x-2 text-slate-400">
            <Play className="w-4 h-4 text-sky-400" />
            <span className="font-semibold text-slate-300">Judge Guided Scenarios:</span>
          </div>

          <div className="flex flex-wrap gap-2">
            <button
              onClick={() => handleSearch('Maria Delgado')}
              className="px-2.5 py-1 bg-slate-800 hover:bg-slate-700 text-sky-300 rounded font-medium border border-slate-700 transition-all"
            >
              Demo 1: Search Resident
            </button>
            <button
              onClick={async () => {
                setIsLoading(true);
                // Fire 5 simultaneous requests to test Request Coalescing (Singleflight)
                await Promise.all([
                  fetchUnifiedResident('Maria Delgado'),
                  fetchUnifiedResident('Maria Delgado'),
                  fetchUnifiedResident('Maria Delgado'),
                  fetchUnifiedResident('Maria Delgado'),
                  fetchUnifiedResident('Maria Delgado')
                ]);
                handleSearch('Maria Delgado');
              }}
              className="px-2.5 py-1 bg-slate-800 hover:bg-slate-700 text-emerald-300 rounded font-medium border border-slate-700 transition-all"
            >
              Demo 2: Test 5x Concurrent Request Coalescing
            </button>
            <button
              onClick={() => setIsChaosOpen(true)}
              className="px-2.5 py-1 bg-slate-800 hover:bg-slate-700 text-amber-300 rounded font-medium border border-slate-700 transition-all"
            >
              Demo 3: Resilience Lab / Telemetry
            </button>
          </div>
        </div>

        {/* Core Unified Dashboard View */}
        {data && (
          <div className="space-y-6">

            {/* Row 1: Resident Demographic Profile & Benefits Information */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <ResidentCard
                resident={data.resident}
                sourceStatus={data.sources.resident_index}
                onOpenLineage={() => setIsLineageOpen(true)}
              />

              <BenefitsCard
                benefits={data.benefits}
                sourceStatus={data.sources.benefits_register}
              />
            </div>

            {/* Row 2: Data Quality Score & Source Health Intelligence */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <DataQualityCard
                dataQuality={data.data_quality}
                identityMatch={data.identity_match}
              />

              <SourceHealthCard health={health} />
            </div>

            {/* Floating Action Buttons for Data Lineage & Request Trace */}
            <div className="flex items-center justify-end space-x-3 pt-2">
              <button
                onClick={() => setIsLineageOpen(true)}
                className="px-4 py-2 bg-slate-900 hover:bg-slate-800 text-sky-400 border border-slate-800 hover:border-sky-500/30 rounded-xl text-xs font-semibold transition-all flex items-center space-x-2 shadow-lg"
              >
                <HelpCircle className="w-4 h-4" />
                <span>Explainable Data Lineage</span>
              </button>

              <button
                onClick={() => setIsTraceOpen(true)}
                className="px-4 py-2 bg-slate-900 hover:bg-slate-800 text-emerald-400 border border-slate-800 hover:border-emerald-500/30 rounded-xl text-xs font-semibold transition-all flex items-center space-x-2 shadow-lg"
              >
                <Activity className="w-4 h-4" />
                <span>View Request Incident Trace ({data.trace.length} steps)</span>
              </button>
            </div>

          </div>
        )}

      </main>

      {/* Modals & Drawers */}
      {data && (
        <>
          <DataLineageModal
            isOpen={isLineageOpen}
            onClose={() => setIsLineageOpen(false)}
            lineage={data.lineage}
          />

          <RequestTraceModal
            isOpen={isTraceOpen}
            onClose={() => setIsTraceOpen(false)}
            trace={data.trace}
          />
        </>
      )}

      <ResilienceLab
        isOpen={isChaosOpen}
        onClose={() => setIsChaosOpen(false)}
        onRefreshData={() => handleSearch(query)}
      />

      {/* Footer */}
      <footer className="border-t border-slate-800 bg-slate-950 py-4 mt-12 text-center text-xs text-slate-400">
        <p>Brite Spark 2026 Problem Statement: No Wrong Door · Autonomous Resilient Resident Integration Platform</p>
      </footer>
    </div>
  );
};
