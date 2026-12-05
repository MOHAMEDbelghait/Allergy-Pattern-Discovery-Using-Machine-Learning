import { api } from "@/lib/api";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { EmptyState } from "@/components/empty-state";
import {
  Table, TableBody, TableCell, TableHead, TableHeader, TableRow,
} from "@/components/ui/table";

export const dynamic = "force-dynamic";

export default async function RulesPage() {
  const { rules, total, empty_state } = await api.associationRules();

  const supportBuckets = rules.reduce<Record<string, number>>((acc, r) => {
    const bucket = r.support < 0.05 ? "<5%" : r.support < 0.2 ? "5–20%" : ">20%";
    acc[bucket] = (acc[bucket] ?? 0) + 1;
    return acc;
  }, {});

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold text-navy-900">Association Rule Analysis</h1>
        <p className="mt-1 text-sm text-slate-600">
          Distribution and quality metrics of mined rules. Lift &gt; 1 indicates
          co-occurrence stronger than independence would predict.
        </p>
      </div>

      {empty_state ? (
        <EmptyState state={empty_state} />
      ) : (
        <>
          <div className="grid gap-4 md:grid-cols-3">
            <Card>
              <CardContent className="p-4">
                <p className="text-xs text-slate-500">Total rules</p>
                <p className="text-2xl font-semibold text-navy-900">{total}</p>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="p-4">
                <p className="text-xs text-slate-500">Median lift</p>
                <p className="text-2xl font-semibold text-navy-900">
                  {(() => {
                    const lifts = rules.map((r) => r.lift).sort((a, b) => a - b);
                    return lifts.length ? lifts[Math.floor(lifts.length / 2)].toFixed(2) : "—";
                  })()}
                </p>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="p-4">
                <p className="text-xs text-slate-500">Support distribution</p>
                <div className="mt-1 flex flex-wrap gap-1">
                  {Object.entries(supportBuckets).map(([k, v]) => (
                    <Badge key={k} variant="secondary">{k}: {v}</Badge>
                  ))}
                </div>
              </CardContent>
            </Card>
          </div>

          <Card>
            <CardHeader>
              <CardTitle>All rules</CardTitle>
              <CardDescription>
                Full listing sorted by confidence. Synthetic fixtures are
                labelled and excluded from research interpretation.
              </CardDescription>
            </CardHeader>
            <CardContent>
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>#</TableHead>
                    <TableHead>Rule</TableHead>
                    <TableHead className="text-right">Support</TableHead>
                    <TableHead className="text-right">Confidence</TableHead>
                    <TableHead className="text-right">Lift</TableHead>
                    <TableHead>Source</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {[...rules]
                    .sort((a, b) => b.confidence - a.confidence)
                    .map((r, i) => (
                      <TableRow key={i}>
                        <TableCell className="text-slate-400">{i + 1}</TableCell>
                        <TableCell>
                          {r.antecedents.join(" ∧ ")} → {r.consequents.join(", ")}
                        </TableCell>
                        <TableCell className="text-right">{r.support.toFixed(4)}</TableCell>
                        <TableCell className="text-right">{r.confidence.toFixed(3)}</TableCell>
                        <TableCell className="text-right">{r.lift.toFixed(2)}</TableCell>
                        <TableCell>
                          <Badge variant="outline">{r.dataset}</Badge>
                          {r.is_synthetic && (
                            <Badge variant="warning" className="ml-1">synthetic</Badge>
                          )}
                        </TableCell>
                      </TableRow>
                    ))}
                </TableBody>
              </Table>
            </CardContent>
          </Card>
        </>
      )}
    </div>
  );
}
