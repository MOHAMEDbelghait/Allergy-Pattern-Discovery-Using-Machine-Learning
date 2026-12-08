import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Disclaimer } from "@/components/disclaimer";
import { api } from "@/lib/api";

export const dynamic = "force-dynamic";

export default async function ExperimentsPage() {
  const { experiments, total } = await api.experiments().catch(() => ({
    experiments: [],
    total: 0,
  }));

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold text-navy-900">Semi-Supervised Feasibility</h1>
        <p className="mt-1 text-sm text-slate-600">
          Step 8 investigated whether label propagation, label spreading, or
          self-training are valid on this dataset. Conclusion: not feasible as
          a meaningful experiment — see below.
        </p>
      </div>

      <Disclaimer />

      <Card>
        <CardHeader>
          <CardTitle>Why semi-supervised learning was not run</CardTitle>
          <CardDescription>
            Evidence from the feasibility investigation (reports/semi_supervised_feasibility.md).
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-3 text-sm text-slate-600">
          <ul className="list-disc space-y-2 pl-5">
            <li>
              The <code>Sensitization</code> column is <strong>derived from the
              allergen measurements themselves</strong> (IgE &gt; 0.3 kUA/L), not
              an independent clinical outcome. Using allergen features to
              predict it is target leakage — a circular experiment.
            </li>
            <li>
              The real challenge outcomes (confirmed allergy diagnoses) were
              distributed separately and are <strong>not in this dataset</strong>;
              obtaining them requires contacting the study team.
            </li>
            <li>
              There is no genuine unlabelled pool — every patient already has a
              (derived) label, so semi-supervised methods would only simulate a
              scenario that does not exist in the data.
            </li>
            <li>
              Clinical-only features could predict the derived label without
              leakage, but that measures a weak proxy, not allergy status.
            </li>
          </ul>
          <p>
            If diagnosis labels are obtained in the future, supervised
            per-chip models become legitimate and semi-supervised learning may
            be justified by genuinely missing outcomes.
          </p>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Experiment registry</CardTitle>
          <CardDescription>
            {total} persisted experiment(s) in <code>artifacts/experiments</code>.
          </CardDescription>
        </CardHeader>
        <CardContent>
          {total === 0 ? (
            <p className="text-sm text-slate-500">
              No supervised/semi-supervised experiments have been run — by
              design. The approved ML approach for this project is association
              rule mining (Apriori and FP-Growth), whose results are shown in
              the Association Explorer and Algorithm Comparison sections.
            </p>
          ) : (
            <p className="text-sm text-slate-500">{total} experiment(s) recorded.</p>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
