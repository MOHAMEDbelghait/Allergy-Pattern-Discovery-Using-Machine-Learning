import { ShieldAlert } from "lucide-react";

export const DISCLAIMER_TEXT =
  "These results identify statistical co-occurrence patterns in allergen-specific IgE measurements. They do not establish causation, diagnose allergies, or replace professional medical evaluation.";

export function Disclaimer({ className = "" }: { className?: string }) {
  return (
    <div
      className={`flex items-start gap-2 rounded-md border border-amber-200 bg-amber-50 px-3 py-2 text-xs text-amber-900 ${className}`}
      role="note"
    >
      <ShieldAlert className="mt-0.5 h-3.5 w-3.5 shrink-0" aria-hidden />
      <p>{DISCLAIMER_TEXT}</p>
    </div>
  );
}
