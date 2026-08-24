export interface Address {
  line?: string;
  city?: string;
}

export interface ResidentRecord {
  id: string;
  first_name: string;
  last_name: string;
  date_of_birth: string;
  address?: Address;
  phone?: string;
  program_status?: string;
  last_contact?: string;
}

export interface BenefitRecord {
  reference: string;
  benefit_code: string;
  benefit_name?: string;
  status?: string;
  award_date?: string;
  review_due?: string;
  monthly_amount?: string;
}

export interface IdentityMatchResult {
  status: 'matched' | 'possible_match' | 'unmatched';
  confidence: number;
  method: string;
  reasons: string[];
}

export interface SourceDetail {
  status: 'available' | 'unavailable' | 'degraded';
  latency_ms?: number;
  error?: string;
  stale: boolean;
  circuit_state?: string;
}

export interface SourcesStatus {
  resident_index: SourceDetail;
  benefits_register: SourceDetail;
}

export interface DataQuality {
  overall_confidence: number;
  confidence_tier: 'HIGH CONFIDENCE' | 'PARTIAL DATA' | 'LOW CONFIDENCE';
  is_partial: boolean;
  is_stale: boolean;
  score_breakdown: Record<string, number>;
}

export interface TraceStep {
  timestamp: string;
  step: string;
  detail: string;
  duration_ms?: number;
}

export interface DataLineageField {
  value: any;
  source: string;
  retrieved_at: string;
  status: 'Fresh' | 'Stale' | 'Calculated';
  confidence: number;
}

export interface UnifiedResidentResponse {
  resident?: ResidentRecord;
  benefits?: BenefitRecord;
  identity_match?: IdentityMatchResult;
  sources: SourcesStatus;
  data_quality: DataQuality;
  lineage: Record<string, DataLineageField>;
  trace: TraceStep[];
}

export interface ResidentSearchResultItem {
  resident: ResidentRecord;
  benefits?: BenefitRecord;
  identity_match?: IdentityMatchResult;
  data_quality_score: number;
}

export interface ResidentSearchResponse {
  query: string;
  total: number;
  results: ResidentSearchResultItem[];
  sources_status: SourcesStatus;
}

export interface SystemHealthReport {
  overall: 'healthy' | 'degraded';
  timestamp: number;
  sources: Record<string, {
    status: string;
    latency_ms: number;
    success_rate: number;
    observed_failure_rate?: number;
    total_requests?: number;
    failed_requests?: number;
    retries_count?: number;
    timeouts_count?: number;
    circuit_state: string;
    failure_count: number;
    last_success?: number;
    last_failure?: number;
  }>;
  cache: {
    total_entries: number;
    fresh: number;
    stale: number;
    expired: number;
    stale_fallbacks_served?: number;
  };
  singleflight?: {
    coalesced_requests_count: number;
  };
}

export interface ChaosConfig {
  resident_index_failure?: boolean;
  resident_index_duplicates?: boolean;
  benefits_register_failure?: boolean;
  benefits_register_slow?: boolean;
  benefits_delay_seconds?: number;
  reset_circuit_breakers?: boolean;
  clear_cache?: boolean;
}
