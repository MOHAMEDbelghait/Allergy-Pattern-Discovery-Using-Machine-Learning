import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

export const dynamic = "force-static";

export default function MethodologyPage() {
  return (
    <div className="max-w-3xl space-y-6">
      <div>
        <h1 className="text-2xl font-semibold text-navy-900">Methodology &amp; Project Information</h1>
        <p className="mt-1 text-sm text-slate-600">
          How this platform works and the limits of what it can tell you.
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Purpose</CardTitle>
          <CardDescription>
            A research and educational platform for exploring allergy
            laboratory data and comparing association mining and
            semi-supervised learning methods.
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
          <CardTitle>Association mining</CardTitle>
          <CardDescription>Apriori and FP-Growth via mlxtend.</CardDescription>
        </CardHeader>
        <CardContent className="space-y-2 text-sm text-slate-600">
          <p>
            Lab results are converted into transactions (sets of positive
            findings), and algorithms mine frequent itemsets and rules.
          </p>
          <ul className="list-disc space-y-1 pl-5">
            <li><strong>Support</strong> — fraction of transactions containing the itemset.</li>
            <li><strong>Confidence</strong> — P(consequent | antecedent).</li>
            <li><strong>Lift</strong> — observed vs. expected co-occurrence under independence.</li>
          </ul>
          <p>
            <strong>Association ≠ causation.</strong> Confounding (e.g. season,
            geography, testing panel composition) can produce strong rules
            with no biological mechanism.
          </p>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Semi-supervised learning</CardTitle>
          <CardDescription>
            Label Propagation, Label Spreading, and Self-training.
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-2 text-sm text-slate-600">
          <p>
            These methods leverage unlabelled data alongside a small labelled
            subset. No algorithm is assumed appropriate up front: datasets and
            label distributions are inspected first, and algorithm choice is
            justified per experiment.
          </p>
          <p>
            Explicitly excluded: deep learning, neural networks, transformers,
            autoencoders, and all clustering algorithms (K-Means, DBSCAN,
            hierarchical).
          </p>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Data integrity</CardTitle>
          <CardDescription>How results are produced and labelled.</CardDescription>
        </CardHeader>
        <CardContent className="space-y-2 text-sm text-slate-600">
          <ul className="list-disc space-y-1 pl-5">
            <li>Endpoints return real persisted experiment artifacts only — never fabricated results.</li>
            <li>Empty states are shown explicitly when no data or experiments exist.</li>
            <li>Synthetic fixtures are clearly labelled and excluded from research interpretation.</li>
            <li>Large datasets and medical data are kept out of Git via .gitignore.</li>
          </ul>
        </CardContent>
      </Card>
    </div>
  );
}
