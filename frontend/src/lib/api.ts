const API_BASE =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

async function getJson<T>(path: string): Promise<T> {
  const res = await fetch(`${API_BASE}/api${path}`, {
    cache: "no-store",
  });
  if (!res.ok) {
    throw new Error(`API request failed: ${res.status} ${res.statusText}`);
  }
  return res.json() as Promise<T>;
}

export interface RuleQuery {
  chip?: string;
  scope?: "curated" | "full";
  min_confidence?: number;
  min_support?: number;
  min_lift?: number;
  allergen?: string;
  sort?: string;
  limit?: number;
  offset?: number;
}

function ruleQueryString(q: RuleQuery): string {
  const params = new URLSearchParams();
  for (const [k, v] of Object.entries(q)) {
    if (v !== undefined && v !== null && v !== "") params.set(k, String(v));
  }
  const s = params.toString();
  return s ? `?${s}` : "";
}

export const api = {
  health: () => getJson<import("@/types").HealthResponse>("/health"),
  datasets: () => getJson<import("@/types").DatasetMetadata[]>("/datasets"),
  overview: () => getJson<import("@/types").OverviewStats>("/overview"),
  experiments: () =>
    getJson<import("@/types").ExperimentsResponse>("/experiments"),
  chips: () => getJson<import("@/types").ChipsResponse>("/chips"),
  associationSummary: () =>
    getJson<import("@/types").AssociationSummaryResponse>("/association/summary"),
  associationComparison: () =>
    getJson<import("@/types").ComparisonResponse>("/association/comparison"),
  associationRules: (q: RuleQuery = {}) =>
    getJson<import("@/types").RulesResponse>(`/association/rules${ruleQueryString(q)}`),
  associationRuleDetail: (chip: string, ruleId: string, scope: "curated" | "full" = "curated") =>
    getJson<import("@/types").RuleDetailResponse>(
      `/association/rules/detail?${new URLSearchParams({ chip, rule_id: ruleId, scope }).toString()}`
    ),
  associationAllergens: (chip?: string) =>
    getJson<{ allergens: import("@/types").AllergenEntry[]; total: number }>(
      `/association/allergens${chip ? `?chip=${chip}` : ""}`
    ),
};
