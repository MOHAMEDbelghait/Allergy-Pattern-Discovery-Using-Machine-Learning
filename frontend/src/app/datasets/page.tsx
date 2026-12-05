import { api } from "@/lib/api";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { EmptyState } from "@/components/empty-state";
import {
  Table, TableBody, TableCell, TableHead, TableHeader, TableRow,
} from "@/components/ui/table";

export const dynamic = "force-dynamic";

function formatBytes(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

export default async function DatasetsPage() {
  const datasets = await api.datasets().catch(() => []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold text-navy-900">Dataset Explorer</h1>
        <p className="mt-1 text-sm text-slate-600">
          Files discovered under <code>data/raw</code>, <code>data/processed</code>{" "}
          and <code>data/transactions</code>.
        </p>
      </div>

      {datasets.length === 0 ? (
        <EmptyState
          state={{
            empty: true,
            message: "No datasets found.",
            hint: "Add CSV or Parquet files to the data directories, then refresh.",
          }}
        />
      ) : (
        <Card>
          <CardHeader>
            <CardTitle>Available datasets</CardTitle>
            <CardDescription>
              Metadata only — row contents are not exposed through the API.
            </CardDescription>
          </CardHeader>
          <CardContent>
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
          </CardContent>
        </Card>
      )}
    </div>
  );
}
