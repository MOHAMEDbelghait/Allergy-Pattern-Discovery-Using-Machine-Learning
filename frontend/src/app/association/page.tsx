import { RuleExplorer } from "./rule-explorer";

export const dynamic = "force-dynamic";

export default function AssociationPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold text-navy-900">Association Rule Explorer</h1>
        <p className="mt-1 text-sm text-slate-600">
          Browse curated shortlists or query the full final rule tables mined
          with Apriori and FP-Growth (verified identical). Filter by
          confidence, support, lift, or allergen code.
        </p>
      </div>
      <RuleExplorer />
    </div>
  );
}
