import { EmptyState as EmptyStateType } from "@/types";
import { Card, CardContent } from "@/components/ui/card";
import { Inbox } from "lucide-react";

export function EmptyState({ state, title }: { state: EmptyStateType; title?: string }) {
  return (
    <Card>
      <CardContent className="flex flex-col items-center justify-center gap-2 py-12 text-center">
        <Inbox className="h-8 w-8 text-slate-300" aria-hidden />
        <p className="text-sm font-medium text-slate-700">{title ?? state.message}</p>
        {state.hint && <p className="max-w-md text-xs text-slate-500">{state.hint}</p>}
      </CardContent>
    </Card>
  );
}
