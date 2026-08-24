import { UnifiedResidentResponse, ResidentSearchResponse, SystemHealthReport, ChaosConfig } from '../types';

const API_BASE = '/api/v1';

export async function fetchUnifiedResident(residentId: string): Promise<UnifiedResidentResponse> {
  const resp = await fetch(`${API_BASE}/residents/${encodeURIComponent(residentId)}`);
  if (!resp.ok) {
    throw new Error(`API Error: ${resp.status} ${resp.statusText}`);
  }
  return resp.json();
}

export async function searchResidents(query: string): Promise<ResidentSearchResponse> {
  const resp = await fetch(`${API_BASE}/residents/search?q=${encodeURIComponent(query)}`);
  if (!resp.ok) {
    throw new Error(`API Error: ${resp.status} ${resp.statusText}`);
  }
  return resp.json();
}

export async function fetchSystemHealth(): Promise<SystemHealthReport> {
  const resp = await fetch(`${API_BASE}/system/health`);
  if (!resp.ok) {
    throw new Error(`System Health Error: ${resp.status}`);
  }
  return resp.json();
}

export async function triggerChaosConfig(config: ChaosConfig): Promise<any> {
  const resp = await fetch(`${API_BASE}/admin/chaos`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(config),
  });
  if (!resp.ok) {
    throw new Error(`Admin Chaos Error: ${resp.status}`);
  }
  return resp.json();
}
