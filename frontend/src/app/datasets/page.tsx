import { api } from "@/lib/api";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { EmptyState } from "@/components/empty-state";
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

function formatBytes(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

export default async function DatasetsPage() {
  const [datasets, chips] = await Promise.all([
    api.datasets().catch(() => []),
    api.chips().catch(() => null),
  ]);
  const chipEntries = chips ? Object.values(chips.chips) : [];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold text-navy-900">Dataset Explorer</h1>
        <p className="mt-1 text-sm text-slate-600">
          The Allergen Chip Challenge (ACC) dataset: allergen-specific IgE
          measurements from three microarray panels.
        </p>
      </div>

      <Disclaimer />

      <Card>
        <CardHeader>
          <CardTitle>Measurement methodology</CardTitle>
          <CardDescription>
            How raw allergen measurements become mining transactions.
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-2 text-sm text-slate-600">
          <ul className="list-disc space-y-1 pl-5">
            <li>
              <strong>Positivity threshold:</strong> a measurement is positive
              when allergen-specific IgE &gt; <strong>0.3 kUA/L</strong>.
            </li>
            <li>
              <strong>Unknown values:</strong> <code>-1</code> codes and
              structural panel gaps are <em>never</em> treated as negative.
              Patients with any unknown measurement are excluded from the
              complete-case transaction set used for rule mining.
            </li>
            <li>
              <strong>Chip separation:</strong> ISAC_V1, ISAC_V2 and ALEX have
              different allergen panels and are analysed completely
              independently — no cross-chip merging.
            </li>
            <li>
              <strong>Transactions:</strong> each patient becomes a set of
              positive allergen items; empty transactions are dropped.
            </li>
          </ul>
        </CardContent>
      </Card>

      <div className="grid gap-4 md:grid-cols-3">
        {chipEntries.map((c) => (
          <Card key={c.chip}>
            <CardHeader className="pb-2">
              <CardTitle className="text-base">
                {CHIP_LABELS[c.chip.toLowerCase()] ?? c.chip}
              </CardTitle>
              <CardDescription>{c.panel_allergens} allergens on panel</CardDescription>
            </CardHeader>
            <CardContent>
              <dl className="space-y-1 text-sm">
                <div className="flex justify-between">
                  <dt className="text-slate-500">Patients</dt>
                  <dd className="font-medium text-navy-900">{c.patients.toLocaleString()}</dd>
                </div>
                <div className="flex justify-between">
                  <dt className="text-slate-500">Positive measurements</dt>
                  <dd className="font-medium text-navy-900">{c.positive_measurements.toLocaleString()}</dd>
                </div>
                <div className="flex justify-between">
                  <dt className="text-slate-500">Transactions used</dt>
                  <dd className="font-medium text-navy-900">{c.transactions_used.toLocaleString()}</dd>
                </div>
                <div className="flex justify-between">
                  <dt className="text-slate-500">Excluded (incomplete)</dt>
                  <dd className="font-medium text-navy-900">{c.incomplete_case_patients}</dd>
                </div>
                <div className="flex justify-between">
                  <dt className="text-slate-500">Empty transactions</dt>
                  <dd className="font-medium text-navy-900">{c.empty_transactions}</dd>
                </div>
                <div className="flex justify-between">
                  <dt className="text-slate-500">Mean items / transaction</dt>
                  <dd className="font-medium text-navy-900">{c.mean_items_per_transaction}</dd>
                </div>
                <div className="flex justify-between">
                  <dt className="text-slate-500">Unknown/missing cells</dt>
                  <dd className="font-medium text-navy-900">{c.unknown_or_missing_cells.toLocaleString()}</dd>
                </div>
              </dl>
            </CardContent>
          </Card>
        ))}
        {chipEntries.length === 0 && (
          <EmptyState
            state={{
              empty: true,
              message: "Chip statistics unavailable.",
              hint: "Expected artifacts/final/dataset_stats.json.",
            }}
          />
        )}
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Data files</CardTitle>
          <CardDescription>
            Files discovered under <code>data/raw</code>, <code>data/processed</code>{" "}
            and <code>data/transactions</code>.
          </CardDescription>
        </CardHeader>
        <CardContent>
          {datasets.length === 0 ? (
            <EmptyState
              state={{
                empty: true,
                message: "No dataset files found.",
                hint: "Add CSV or Parquet files to the data directories, then refresh.",
              }}
            />
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Name</TableHead>
                  <TableHead>Kind</TableHead>
                  <TableHead>Size</TableHead>
                  <TableHead>Modified</TableHead>
                  <TableHead>Type</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {datasets.map((d) => (
                  <TableRow key={`${d.kind}/${d.name}`}>
                    <TableCell className="font-medium text-navy-900">{d.name}</TableCell>
                    <TableCell>
                      <Badge variant="outline">{d.kind}</Badge>
                    </TableCell>
                    <TableCell>{formatBytes(d.size_bytes)}</TableCell>
                    <TableCell>{new Date(d.modified_at).toLocaleDateString()}</TableCell>
                    <TableCell>
                      {d.is_synthetic ? (
                        <Badge variant="warning">synthetic</Badge>
                      ) : (
                        <Badge variant="secondary">real</Badge>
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
