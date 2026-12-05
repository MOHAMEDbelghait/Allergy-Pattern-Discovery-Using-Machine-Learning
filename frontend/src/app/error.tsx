"use client";

import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { AlertTriangle } from "lucide-react";

export default function ErrorPage({ reset }: { error: Error; reset: () => void }) {
  return (
    <Card className="max-w-lg">
      <CardContent className="flex flex-col items-center gap-3 py-10 text-center">
        <AlertTriangle className="h-8 w-8 text-amber-500" aria-hidden />
        <p className="font-medium text-navy-900">Something went wrong</p>
        <p className="text-sm text-slate-500">
          The backend API may be unavailable. Check that the FastAPI service is
          running on the configured address.
        </p>
        <Button variant="outline" onClick={reset}>Try again</Button>
      </CardContent>
    </Card>
  );
}
