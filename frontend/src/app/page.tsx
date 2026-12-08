import { api } from "@/lib/api";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Disclaimer } from "@/components/disclaimer";
import { Database, Microscope, ShieldAlert, Workflow } from "lucide-react";

export const dynamic = "force-dynamic";

const CHIP_LABELS: Record<string, string> = {
  isac_v1: "ISAC V1",
  isac_v2: "ISAC V2",
  alex: "ALEX",
};

export default async function OverviewPage() {
  const [chips, summary, health] = await Promise.all([
    api.chips().catch(() => null),
    api.associationSummary().catch(() => null),
    api.health().catch(() => null),
  ]);

  const chipEntries = chips ? Object.values(chips.chips) : [];
  const summaries = summary ? Object.values(summary.chips) : [];
  const totalPatients = chipEntries.reduce((a, c) => a + c.patients, 0);
  const totalFinalRules = summaries.reduce((a, s) => a + s.n_final_rules, 0);
  const totalCurated = summaries.reduce((a, s) => a + s.n_curated_rules, 0);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold text-navy-900">Overview</h1>
        <p className="mt-1 text-sm text-slate-600">
          Allergy Pattern Discovery — association-rule analysis of the French
          Allergen Chip Challenge (ACC) dataset using Apriori and FP-Growth.
        </p>
      </div>

      <Disclaimer />

      <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
        <Card>
          <CardContent className="flex items-center gap-3 p-4">
            <div className="rounded-md bg-navy-50 p-2">
              <Database className="h-5 w-5 text-navy-700" aria-hidden />
            </div>
            <div>
              <p className="text-xs text-slate-500">Patients</p>
              <p className="text-xl font-semibold text-navy-900">
                {totalPatients ? totalPatients.toLocaleString() : "—"}
              </p>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="flex items-center gap-3 p-4">
            <div className="rounded-md bg-navy-50 p-2">
              <Microscope className="h-5 w-5 text-navy-700" aria-hidden />
            </div>
            <div>
              <p className="text-xs text-slate-500">Final rules</p>
              <p className="text-xl font-semibold text-navy-900">
                {totalFinalRules ? totalFinalRules.toLocaleString() : "—"}
              </p>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="flex items-center gap-3 p-4">
            <div className="rounded-md bg-navy-50 p-2">
              <Workflow className="h-5 w-5 text-navy-700" aria-hidden />
            </div>
            <div>
              <p className="text-xs text-slate-500">Curated rules</p>
              <p className="text-xl font-semibold text-navy-900">
                {totalCurated ? totalCurated.toLocaleString() : "—"}
              </p>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="flex items-center gap-3 p-4">
            <div className="rounded-md bg-navy-50 p-2">
              <ShieldAlert className="h-5 w-5 text-navy-700" aria-hidden />
            </div>
            <div>
              <p className="text-xs text-slate-500">API Status</p>
              <p className="text-xl font-semibold text-navy-900">
                {health ? health.status : "offline"}
              </p>
            </div>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Chip datasets</CardTitle>
          <CardDescription>
            Three microarray panels, analysed independently. Patient-level
            records are never exposed by this platform.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid gap-4 md:grid-cols-3">
            {chipEntries.map((c) => {
              const s = summaries.find((x) => x.chip === c.chip.toLowerCase());
              return (
                <div key={c.chip} className="rounded-md border border-slate-200 p-4">
                  <div className="flex items-center justify-between">
                    <p className="font-medium text-navy-900">{CHIP_LABELS[c.chip.toLowerCase()] ?? c.chip}</p>
                    <Badge variant="secondary">{c.panel_allergens} allergens</Badge>
                  </div>
                  <dl className="mt-3 space-y-1 text-sm text-slate-600">
                    <div className="flex justify-between">
                      <dt>Patients</dt>
                      <dd className="font-medium text-navy-900">{c.patients.toLocaleString()}</dd>
                    </div>
                    <div className="flex justify-between">
                      <dt>Positive results (&gt;0.3)</dt>
                      <dd className="font-medium text-navy-900">{c.positive_measurements.toLocaleString()}</dd>
                    </div>
                    <div className="flex justify-between">
                      <dt>Transactions used</dt>
                      <dd className="font-medium text-navy-900">{c.transactions_used.toLocaleString()}</dd>
                    </div>
                    {s && (
                      <div className="flex justify-between">
                        <dt>Final / curated rules</dt>
                        <dd className="font-medium text-navy-900">
                          {s.n_final_rules.toLocaleString()} / {s.n_curated_rules}
                        </dd>
                      </div>
                    )}
                  </dl>
                </div>
              );
            })}
            {chipEntries.length === 0 && (
              <p className="text-sm text-slate-500">Dataset statistics unavailable.</p>
            )}
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Key experiment results</CardTitle>
          <CardDescription>
            Final configuration: min_support 0.05, min_confidence 0.7,
            max_len 4 — verified identical for Apriori and FP-Growth.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-slate-600">
            Association rules were mined per chip on binary transactions of
            allergen-specific IgE measurements above the 0.3 kUA/L positivity
            threshold. Curated shortlists of 20 interpretable rules per chip
            were selected in Step 11; the full rule tables remain queryable via
            the Association Rule Explorer.
          </p>
          <p className="mt-2 text-sm text-slate-600">
            Dominant co-occurrence families include dust mites
            (Dermatophagoides), pollen cross-reactors (birch/hazel/grass),
            cockroach, latex, and Blomia mites — statistical patterns only,
            not biological explanations.
          </p>
        </CardContent>
      </Card>
    </div>
  );
}
