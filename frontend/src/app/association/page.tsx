import { api } from "@/lib/api";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { EmptyState } from "@/components/empty-state";
import {
  Table, TableBody, TableCell, TableHead, TableHeader, TableRow,
} from "@/components/ui/table";

export const dynamic = "force-dynamic";

export default async function AssociationPage() {
  const { rules, total, empty_state } = await api.associationRules();

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold text-navy-900">Allergen Association Explorer</h1>
        <p className="mt-1 text-sm text-slate-600">
          Co-occurrence patterns mined with Apriori and FP-Growth. These are
          statistical associations, not causal or diagnostic relationships.
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Top rules by lift</CardTitle>
          <CardDescription>
            {total} rule{total === 1 ? "" : "s"} available from persisted experiments.
          </CardDescription>
        </CardHeader>
        <CardContent>
          {empty_state ? (
            <EmptyState state={empty_state} />
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Antecedents</TableHead>
                  <TableHead>Consequents</TableHead>
                  <TableHead className="text-right">Support</TableHead>
                  <TableHead className="text-right">Confidence</TableHead>
                  <TableHead className="text-right">Lift</TableHead>
                  <TableHead>Algorithm</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {[...rules]
                  .sort((a, b) => b.lift - a.lift)
                  .slice(0, 50)
                  .map((r, i) => (
                    <TableRow key={i}>
                      <TableCell>{r.antecedents.join(", ")}</TableCell>
                      <TableCell>{r.consequents.join(", ")}</TableCell>
                      <TableCell className="text-right">{r.support.toFixed(3)}</TableCell>
                      <TableCell className="text-right">{r.confidence.toFixed(3)}</TableCell>
                      <TableCell className="text-right font-medium">{r.lift.toFixed(2)}</TableCell>
                      <TableCell>
                        <Badge variant="outline">{r.algorithm}</Badge>
                        {r.is_synthetic && (
                          <Badge variant="warning" className="ml-1">synthetic</Badge>
                        )}
                      </TableCell>
                    </TableRow>
                  ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
