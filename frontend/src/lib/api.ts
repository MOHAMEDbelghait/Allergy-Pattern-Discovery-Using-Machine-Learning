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

export const api = {
  health: () => getJson<import("@/types").HealthResponse>("/health"),
  datasets: () => getJson<import("@/types").DatasetMetadata[]>("/datasets"),
  overview: () => getJson<import("@/types").OverviewStats>("/overview"),
  associationRules: () =>
    getJson<import("@/types").AssociationRulesResponse>("/association/rules"),
  experiments: () =>
    getJson<import("@/types").ExperimentsResponse>("/experiments"),
};
