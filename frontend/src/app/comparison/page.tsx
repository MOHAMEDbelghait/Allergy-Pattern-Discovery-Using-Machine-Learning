import { api } from "@/lib/api";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Disclaimer } from "@/components/disclaimer";
import {
  Table, TableBody, TableCell, TableHead, TableHeader, TableRow,
} from "@/components/ui/table";

export const dynamic = "force-dynamic";

const CHIP_LABELS: Record<string, string> = {
  isac_v1: "ISAC V1",
  isac_v2: "ISAC V2",
  alex: "ALEX",
};

export default async function ComparisonPage() {
  const comparison = await api.associationComparison().catch(() => null);
  const itemsets = comparison?.itemsets ?? [];
  const rules = comparison?.rules ?? [];

  const byChip = (chip: string) => itemsets.filter((r) => r.chip === chip);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold text-navy-900">Algorithm Comparison</h1>
        <p className="mt-1 text-sm text-slate-600">
          Apriori vs FP-Growth on identical transactions. Both algorithms
          produced identical frequent itemsets and supports for every
          configuration — differences are runtime only.
        </p>
      </div>

      <Disclaimer />

      {itemsets.length === 0 ? (
        <Card>
          <CardContent className="p-6 text-sm text-slate-500">
            Comparison artifacts not available.
          </CardContent>
        </Card>
      ) : (
        Object.keys(CHIP_LABELS).map((chip) => {
          const rows = byChip(chip);
          return (
            <Card key={chip}>
              <CardHeader>
                <CardTitle>{CHIP_LABELS[chip]}</CardTitle>
                <CardDescription>
                  Frequent itemset mining, max_len 4. Apriori used the
                  low-memory variant; FP-Growth is the fp-growth implementation.
                </CardDescription>
              </CardHeader>
              <CardContent>
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>Algorithm</TableHead>
                      <TableHead className="text-right">Min support</TableHead>
                      <TableHead className="text-right">Itemsets</TableHead>
                      <TableHead className="text-right">Runtime (s)</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {rows.map((r, i) => (
                      <TableRow key={i}>
                        <TableCell>
                          <Badge variant="outline">
                            {r.algorithm === "apriori" ? "Apriori" : "FP-Growth"}
                          </Badge>
                        </TableCell>
                        <TableCell className="text-right">{r.min_support}</TableCell>
                        <TableCell className="text-right">
                          {r.n_itemsets?.toLocaleString()}
                        </TableCell>
                        <TableCell className="text-right">{r.time_s?.toFixed(2)}</TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </CardContent>
            </Card>
          );
        })
      )}

      {rules.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Rule generation</CardTitle>
            <CardDescription>
              Rule counts are identical for both algorithms (rules derived once
              per configuration after itemset equivalence was verified).
            </CardDescription>
          </CardHeader>
          <CardContent>
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Chip</TableHead>
                  <TableHead className="text-right">Min support</TableHead>
                  <TableHead className="text-right">Min confidence</TableHead>
                  <TableHead className="text-right">Rules</TableHead>
                  <TableHead className="text-right">Mean lift</TableHead>
                  <TableHead className="text-right">Max lift</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {rules.map((r, i) => (
                  <TableRow key={i}>
                    <TableCell>
                      <Badge variant="secondary">
                        {CHIP_LABELS[r.chip] ?? r.chip}
                      </Badge>
                    </TableCell>
                    <TableCell className="text-right">{r.min_support}</TableCell>
                    <TableCell className="text-right">{r.min_confidence}</TableCell>
                    <TableCell className="text-right">{r.n_rules.toLocaleString()}</TableCell>
                    <TableCell className="text-right">{r.mean_lift.toFixed(2)}</TableCell>
                    <TableCell className="text-right">{r.max_lift.toFixed(1)}</TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </CardContent>
        </Card>
      )}

      <Card>
        <CardHeader>
          <CardTitle>Interpretation</CardTitle>
        </CardHeader>
        <CardContent className="space-y-2 text-sm text-slate-600">
          <ul className="list-disc space-y-1 pl-5">
            <li>
              <strong>Apriori</strong> joins candidate itemsets level-by-level;
              with <code>low_memory=True</code> it is faster on the narrower ISAC
              panels at low support thresholds.
            </li>
            <li>
              <strong>FP-Growth</strong> builds a compressed FP-tree and scales
              better on the wider ALEX panel (223 allergens) — about 3.4× faster
              at min_support 0.01.
            </li>
            <li>
              At the selected configuration (min_support 0.05, min_confidence
              0.7) both algorithms finish in about a second; runtime differences
              are immaterial.
            </li>
            <li>
              Because itemsets and supports are identical, algorithm choice does
              not affect the scientific conclusions — only compute time.
            </li>
          </ul>
        </CardContent>
      </Card>
    </div>
  );
}
