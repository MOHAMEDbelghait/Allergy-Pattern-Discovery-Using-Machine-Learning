import { api } from "@/lib/api";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { EmptyState } from "@/components/empty-state";
import { Database, FlaskConical, Microscope, ShieldAlert } from "lucide-react";

export const dynamic = "force-dynamic";

export default async function OverviewPage() {
  const [overview, rules, experiments, health] = await Promise.all([
    api.overview().catch(() => null),
    api.associationRules().catch(() => null),
    api.experiments().catch(() => null),
    api.health().catch(() => null),
  ]);

  const stats = [
    {
      label: "Datasets",
      value: overview ? String(overview.total_datasets) : "—",
      icon: Database,
    },
    {
      label: "Association Rules",
      value: rules ? String(rules.total) : "—",
      icon: Microscope,
    },
    {
      label: "Experiments",
      value: experiments ? String(experiments.total) : "—",
      icon: FlaskConical,
    },
    {
      label: "API Status",
      value: health ? health.status : "offline",
      icon: ShieldAlert,
    },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold text-navy-900">Overview</h1>
        <p className="mt-1 text-sm text-slate-600">
          Research dashboard for allergy laboratory data analysis.
        </p>
      </div>

      <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
        {stats.map(({ label, value, icon: Icon }) => (
          <Card key={label}>
            <CardContent className="flex items-center gap-3 p-4">
              <div className="rounded-md bg-navy-50 p-2">
                <Icon className="h-5 w-5 text-navy-700" aria-hidden />
              </div>
              <div>
                <p className="text-xs text-slate-500">{label}</p>
                <p className="text-xl font-semibold text-navy-900">{value}</p>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      <Card>
        <CardHeader>
          <CardTitle>About this platform</CardTitle>
          <CardDescription>
            Allergy Pattern Discovery explores co-occurrence patterns between
            allergens and tests semi-supervised learning approaches on
            partially labelled data.
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-3 text-sm text-slate-600">
          <p>
            Association rules describe <strong>co-occurrence</strong> in data —
            they do not imply causation, diagnosis, or clinical risk.
          </p>
          <p>
            Datasets marked <Badge variant="warning">synthetic</Badge> are test
            fixtures only; their statistics are not research findings.
          </p>
          {overview?.empty_state && (
            <EmptyState state={overview.empty_state} title="No datasets loaded" />
          )}
        </CardContent>
      </Card>
    </div>
  );
}
