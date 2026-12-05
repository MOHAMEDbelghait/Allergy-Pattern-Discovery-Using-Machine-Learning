import { api } from "@/lib/api";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { EmptyState } from "@/components/empty-state";
import {
  Table, TableBody, TableCell, TableHead, TableHeader, TableRow,
} from "@/components/ui/table";

export const dynamic = "force-dynamic";

export default async function ExperimentsPage() {
  const { experiments, total } = await api.experiments();

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold text-navy-900">Semi-Supervised Experiments</h1>
        <p className="mt-1 text-sm text-slate-600">
          Label Propagation, Label Spreading and Self-training experiments on
          partially labelled data. Algorithm suitability is assessed per
          dataset after inspecting labels.
        </p>
      </div>

      {total === 0 ? (
        <EmptyState
          state={{
            empty: true,
            message: "No experiments have been run yet.",
            hint: "Experiments are executed via the backend ML modules and persisted as artifacts under artifacts/experiments.",
          }}
        />
      ) : (
        <Card>
          <CardHeader>
            <CardTitle>Experiment registry</CardTitle>
            <CardDescription>{total} persisted experiment(s).</CardDescription>
          </CardHeader>
          <CardContent>
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Name</TableHead>
                  <TableHead>Algorithm</TableHead>
                  <TableHead>Dataset</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead>Created</TableHead>
                  <TableHead>Type</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {experiments.map((e) => (
                  <TableRow key={e.experiment_id}>
                    <TableCell className="font-medium text-navy-900">{e.name}</TableCell>
                    <TableCell>
                      <Badge variant="outline">{e.algorithm}</Badge>
                    </TableCell>
                    <TableCell>{e.dataset}</TableCell>
                    <TableCell>
                      <Badge variant={e.status === "completed" ? "success" : "secondary"}>
                        {e.status}
                      </Badge>
                    </TableCell>
                    <TableCell>{new Date(e.created_at).toLocaleString()}</TableCell>
                    <TableCell>
                      {e.is_synthetic ? (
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
