/** API response types mirroring backend/app/schemas/common.py. */

export interface HealthResponse {
  status: string;
  service: string;
  version: string;
  timestamp: string;
}

export interface EmptyState {
  empty: boolean;
  message: string;
  hint?: string | null;
}

export interface DatasetMetadata {
  name: string;
  path: string;
  kind: "raw" | "processed" | "transactions";
  size_bytes: number;
  modified_at: string;
  is_synthetic: boolean;
  description: string;
}

export interface OverviewStats {
  total_datasets: number;
  datasets: DatasetMetadata[];
  empty_state?: EmptyState | null;
}

export interface AssociationRule {
  antecedents: string[];
  consequents: string[];
  support: number;
  confidence: number;
  lift: number;
  algorithm: string;
  dataset: string;
  experiment_id: string;
  is_synthetic: boolean;
}

export interface AssociationRulesResponse {
  rules: AssociationRule[];
  total: number;
  empty_state?: EmptyState | null;
}

export interface ExperimentRecord {
  experiment_id: string;
  name: string;
  algorithm: string;
  dataset: string;
  status: string;
  created_at: string;
  metrics: Record<string, unknown>;
  is_synthetic: boolean;
}

export interface ExperimentsResponse {
  experiments: ExperimentRecord[];
  total: number;
}
