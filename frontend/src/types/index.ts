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

export type ChipId = "isac_v1" | "isac_v2" | "alex";

export interface ChipDatasetStats {
  chip: string;
  patients: number;
  panel_allergens: number;
  positive_measurements: number;
  unknown_or_missing_cells: number;
  complete_case_patients: number;
  incomplete_case_patients: number;
  transactions_used: number;
  empty_transactions: number;
  mean_items_per_transaction: number;
  median_items_per_transaction: number;
  max_items_per_transaction: number;
  positivity_threshold: number;
  unit: string;
}

export interface ChipsResponse {
  chips: Record<string, ChipDatasetStats>;
  empty_state?: EmptyState | null;
}

export interface ChipResultSummary {
  chip: string;
  min_support: number;
  min_confidence: number;
  max_len: number;
  n_final_rules: number;
  n_curated_rules: number;
  mean_lift?: number | null;
  median_lift?: number | null;
  min_support_count?: number | null;
}

export interface AssociationSummaryResponse {
  chips: Record<string, ChipResultSummary>;
  disclaimer: string;
}

export interface AlgorithmComparisonRow {
  chip: string;
  algorithm: string;
  min_support: number;
  max_len: number;
  n_itemsets?: number | null;
  n_rules?: number | null;
  time_s?: number | null;
  n_transactions?: number | null;
}

export interface RuleComparisonRow {
  chip: string;
  min_support: number;
  min_confidence: number;
  n_rules: number;
  mean_lift: number;
  max_lift: number;
}

export interface ComparisonResponse {
  itemsets: AlgorithmComparisonRow[];
  rules: RuleComparisonRow[];
}

export interface MinedRule {
  rule_id: string;
  chip: string;
  antecedents: string[];
  consequents: string[];
  antecedents_named?: string | null;
  consequents_named?: string | null;
  support: number;
  confidence: number;
  lift: number;
  leverage?: number | null;
  conviction?: number | null;
  support_count: number;
  scope: "curated" | "full";
}

export interface RulesResponse {
  rules: MinedRule[];
  total: number;
  limit: number;
  offset: number;
  empty_state?: EmptyState | null;
}

export interface RuleDetailResponse {
  rule: MinedRule;
  metrics: Record<string, number | null>;
}

export interface AllergenEntry {
  chip: string;
  code: string;
}
