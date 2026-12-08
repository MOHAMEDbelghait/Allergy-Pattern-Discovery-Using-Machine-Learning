import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Disclaimer } from "@/components/disclaimer";

export const dynamic = "force-static";

export default function MethodologyPage() {
  return (
    <div className="max-w-3xl space-y-6">
      <div>
        <h1 className="text-2xl font-semibold text-navy-900">Methodology &amp; Project Information</h1>
        <p className="mt-1 text-sm text-slate-600">
          How this platform produces and presents the association-mining
          results, and the limits of what they can tell you.
        </p>
      </div>

      <Disclaimer />

      <Card>
        <CardHeader>
          <CardTitle>Purpose</CardTitle>
          <CardDescription>
            A research and educational platform for exploring co-occurrence
            patterns in allergen-specific IgE measurements from the French
            Allergen Chip Challenge (ACC) dataset.
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-3 text-sm text-slate-600">
          <p>
            <strong>Not a diagnostic tool.</strong> Nothing on this platform
            produces medical predictions, diagnoses, or treatment
            recommendations. Outputs are statistical descriptions of data.
          </p>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Data preprocessing</CardTitle>
          <CardDescription>
            Steps 2–6 of the project pipeline.
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-2 text-sm text-slate-600">
          <ul className="list-disc space-y-1 pl-5">
            <li>
              Clinical columns cleaned; allergen measurement columns audited
              per chip panel.
            </li>
            <li>
              <strong>Positivity threshold &gt; 0.3 kUA/L</strong> (primary,
              per the JACI publication) converts measurements to binary
              positive/negative.
            </li>
            <li>
              <code>-1</code> unknown codes and structural panel gaps are
              preserved as missing — never converted to negative.
            </li>
            <li>
              Duplicate patient profiles investigated (37 identical ISAC_V2
              profiles documented); chip datasets kept strictly separate.
            </li>
          </ul>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Transaction construction</CardTitle>
          <CardDescription>
            Complete-case rule mining, Steps 5 and 7.
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-2 text-sm text-slate-600">
          <ul className="list-disc space-y-1 pl-5">
            <li>Each patient is one transaction; each positive allergen is one item.</li>
            <li>
              Complete-case analysis: patients with any unknown measurement are
              excluded (1 ISAC_V1, 35 ISAC_V2, 0 ALEX patients).
            </li>
            <li>Empty transactions are dropped from mining.</li>
            <li>
              Resulting transactions: 2,350 (ISAC_V1), 746 (ISAC_V2),
              1,139 (ALEX).
            </li>
          </ul>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Association rule mining</CardTitle>
          <CardDescription>
            Apriori and FP-Growth via mlxtend (Steps 7 and 10).
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-2 text-sm text-slate-600">
          <ul className="list-disc space-y-1 pl-5">
            <li>
              Grid: min_support ∈ &#123;0.01, 0.02, 0.05&#125;, min_confidence ∈
              &#123;0.5, 0.7&#125;, max_len = 4.
            </li>
            <li>
              Itemset size capped at 4 after unbounded mining proved
              infeasible; both algorithms verified to return identical
              itemsets and supports for every configuration.
            </li>
            <li>
              <strong>Selected configuration (all chips):</strong> min_support
              0.05, min_confidence 0.7, max_len 4 — the most conservative
              high-confidence setting.
            </li>
            <li>
              Final rule tables retain both directions of inverse rule pairs;
              curated shortlists of 20 interpretable rules per chip were
              selected in Step 11.
            </li>
          </ul>
          <p className="pt-1">
            <strong>Metrics:</strong> support (fraction of transactions),
            confidence P(consequent | antecedent), lift (observed vs.
            independence), leverage, conviction, and absolute
            <code> support_count</code> (number of supporting patients).
          </p>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Limitations</CardTitle>
          <CardDescription>What these results cannot tell you.</CardDescription>
        </CardHeader>
        <CardContent>
          <ul className="list-disc space-y-1 pl-5 text-sm text-slate-600">
            <li>Association ≠ causation — confounding (season, geography, panel composition) can produce strong rules with no biological mechanism.</li>
            <li>Rules describe co-occurrence in this dataset only; they do not diagnose allergy or predict outcomes.</li>
            <li>max_len = 4 caps rule complexity; larger itemsets were not explored.</li>
            <li>Top-lift rules concentrate at low support (~2%), i.e. tens of patients.</li>
            <li>confidence = 1.0 rules (conviction infinite) are flagged rather than treated as automatically reliable.</li>
            <li>Complete-case exclusion may bias toward patients with fuller measurement panels.</li>
            <li>Semi-supervised learning was investigated and found infeasible: the Sensitization label is derived from the measurements (target leakage), and real diagnosis outcomes are not in this dataset.</li>
          </ul>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Data integrity</CardTitle>
          <CardDescription>How results are produced and labelled.</CardDescription>
        </CardHeader>
        <CardContent>
          <ul className="list-disc space-y-1 pl-5 text-sm text-slate-600">
            <li>Endpoints serve only persisted artifacts from Steps 10–11 — never fabricated results.</li>
            <li>Full rule tables are served read-only from Parquet; curated lists from the approved CSVs.</li>
            <li>No Patient_ID or patient-level records are exposed by any endpoint.</li>
            <li>Chip datasets remain strictly separated in every response.</li>
            <li>Large datasets and medical data are kept out of Git via .gitignore.</li>
          </ul>
        </CardContent>
      </Card>
    </div>
  );
}
