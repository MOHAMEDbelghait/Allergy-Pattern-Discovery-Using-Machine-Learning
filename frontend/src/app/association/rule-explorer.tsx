"use client";

import { useCallback, useEffect, useState } from "react";
import { api, RuleQuery } from "@/lib/api";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Disclaimer } from "@/components/disclaimer";
import {
  Table, TableBody, TableCell, TableHead, TableHeader, TableRow,
} from "@/components/ui/table";
import type { MinedRule, RulesResponse } from "@/types";

const CHIPS = [
  { value: "", label: "All chips" },
  { value: "isac_v1", label: "ISAC V1" },
  { value: "isac_v2", label: "ISAC V2" },
  { value: "alex", label: "ALEX" },
];

const PAGE_SIZE = 50;

export function RuleExplorer() {
  const [chip, setChip] = useState("");
  const [scope, setScope] = useState<"curated" | "full">("curated");
  const [minConf, setMinConf] = useState("");
  const [minSupp, setMinSupp] = useState("");
  const [minLift, setMinLift] = useState("");
  const [allergen, setAllergen] = useState("");
  const [offset, setOffset] = useState(0);
  const [data, setData] = useState<RulesResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [expanded, setExpanded] = useState<string | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const q: RuleQuery = {
        scope,
        limit: PAGE_SIZE,
        offset,
        sort: "support_count",
      };
      if (chip) q.chip = chip;
      if (minConf !== "") q.min_confidence = Number(minConf);
      if (minSupp !== "") q.min_support = Number(minSupp);
      if (minLift !== "") q.min_lift = Number(minLift);
      if (allergen.trim()) q.allergen = allergen.trim();
      setData(await api.associationRules(q));
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to load rules.");
      setData(null);
    } finally {
      setLoading(false);
    }
  }, [chip, scope, minConf, minSupp, minLift, allergen, offset]);

  useEffect(() => {
    const t = setTimeout(load, 250);
    return () => clearTimeout(t);
  }, [load]);

  const resetPage = () => setOffset(0);

  const fmt = (v: number | null | undefined, digits = 3) =>
    v === null || v === undefined ? "—" : v.toFixed(digits);

  return (
    <div className="space-y-4">
      <Disclaimer />

      <Card>
        <CardHeader>
          <CardTitle>Filters</CardTitle>
          <CardDescription>
            Curated shortlists contain 20 hand-reviewed rules per chip; the
            full scope queries the complete final rule tables.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="flex flex-wrap items-end gap-3">
            <label className="text-xs text-slate-500">
              Chip
              <select
                className="mt-1 block rounded-md border border-slate-300 px-2 py-1.5 text-sm"
                value={chip}
                onChange={(e) => { setChip(e.target.value); resetPage(); }}
              >
                {CHIPS.map((c) => (
                  <option key={c.value} value={c.value}>{c.label}</option>
                ))}
              </select>
            </label>
            <label className="text-xs text-slate-500">
              Scope
              <select
                className="mt-1 block rounded-md border border-slate-300 px-2 py-1.5 text-sm"
                value={scope}
                onChange={(e) => { setScope(e.target.value as "curated" | "full"); resetPage(); }}
              >
                <option value="curated">Curated (20/chip)</option>
                <option value="full">Full rule tables</option>
              </select>
            </label>
            <label className="text-xs text-slate-500">
              Min confidence
              <input
                className="mt-1 block w-28 rounded-md border border-slate-300 px-2 py-1.5 text-sm"
                type="number" min={0} max={1} step={0.05} placeholder="0"
                value={minConf}
                onChange={(e) => { setMinConf(e.target.value); resetPage(); }}
              />
            </label>
            <label className="text-xs text-slate-500">
              Min support
              <input
                className="mt-1 block w-28 rounded-md border border-slate-300 px-2 py-1.5 text-sm"
                type="number" min={0} max={1} step={0.01} placeholder="0"
                value={minSupp}
                onChange={(e) => { setMinSupp(e.target.value); resetPage(); }}
              />
            </label>
            <label className="text-xs text-slate-500">
              Min lift
              <input
                className="mt-1 block w-28 rounded-md border border-slate-300 px-2 py-1.5 text-sm"
                type="number" min={0} step={0.5} placeholder="0"
                value={minLift}
                onChange={(e) => { setMinLift(e.target.value); resetPage(); }}
              />
            </label>
            <label className="text-xs text-slate-500">
              Allergen code
              <input
                className="mt-1 block w-36 rounded-md border border-slate-300 px-2 py-1.5 text-sm"
                type="text" placeholder="e.g. Der_p"
                value={allergen}
                onChange={(e) => { setAllergen(e.target.value); resetPage(); }}
              />
            </label>
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Association rules</CardTitle>
          <CardDescription>
            {loading
              ? "Loading…"
              : data
                ? `${data.total.toLocaleString()} rule${data.total === 1 ? "" : "s"} match (showing ${data.rules.length})`
                : "No data."}
          </CardDescription>
        </CardHeader>
        <CardContent>
          {error && <p className="text-sm text-red-600">{error}</p>}
          {data && data.rules.length === 0 && !loading && (
            <p className="text-sm text-slate-500">
              No rules match the current filters. Try relaxing the thresholds.
            </p>
          )}
          {data && data.rules.length > 0 && (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Rule</TableHead>
                  <TableHead className="text-right">Support</TableHead>
                  <TableHead className="text-right">Confidence</TableHead>
                  <TableHead className="text-right">Lift</TableHead>
                  <TableHead className="text-right">Leverage</TableHead>
                  <TableHead className="text-right">Patients</TableHead>
                  <TableHead>Chip</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {data.rules.map((r) => (
                  <RuleRow
                    key={`${r.chip}:${r.rule_id}`}
                    rule={r}
                    expanded={expanded === `${r.chip}:${r.rule_id}`}
                    onToggle={() =>
                      setExpanded((cur) =>
                        cur === `${r.chip}:${r.rule_id}` ? null : `${r.chip}:${r.rule_id}`
                      )
                    }
                    fmt={fmt}
                  />
                ))}
              </TableBody>
            </Table>
          )}
          {data && data.total > PAGE_SIZE && (
            <div className="mt-4 flex items-center justify-between">
              <Button
                variant="outline"
                size="sm"
                disabled={offset === 0 || loading}
                onClick={() => setOffset(Math.max(0, offset - PAGE_SIZE))}
              >
                Previous
              </Button>
              <span className="text-xs text-slate-500">
                {offset + 1}–{Math.min(offset + PAGE_SIZE, data.total)} of {data.total.toLocaleString()}
              </span>
              <Button
                variant="outline"
                size="sm"
                disabled={offset + PAGE_SIZE >= data.total || loading}
                onClick={() => setOffset(offset + PAGE_SIZE)}
              >
                Next
              </Button>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}

function RuleRow({
  rule,
  expanded,
  onToggle,
  fmt,
}: {
  rule: MinedRule;
  expanded: boolean;
  onToggle: () => void;
  fmt: (v: number | null | undefined, d?: number) => string;
}) {
  return (
    <>
      <TableRow className="cursor-pointer" onClick={onToggle}>
        <TableCell>
          <span className="text-xs">
            {rule.antecedents.join(" ∧ ")} → {rule.consequents.join(", ")}
          </span>
        </TableCell>
        <TableCell className="text-right">{fmt(rule.support, 4)}</TableCell>
        <TableCell className="text-right">{fmt(rule.confidence)}</TableCell>
        <TableCell className="text-right font-medium">{fmt(rule.lift, 2)}</TableCell>
        <TableCell className="text-right">{fmt(rule.leverage, 4)}</TableCell>
        <TableCell className="text-right">{rule.support_count}</TableCell>
        <TableCell>
          <Badge variant="outline">{rule.chip.replace("_", " ").toUpperCase()}</Badge>
        </TableCell>
      </TableRow>
      {expanded && (
        <TableRow>
          <TableCell colSpan={7} className="bg-slate-50">
            <div className="grid gap-3 py-2 text-xs md:grid-cols-2">
              <div>
                <p className="font-medium text-navy-900">Antecedents</p>
                <p className="text-slate-600">{rule.antecedents.join(", ")}</p>
                {rule.antecedents_named && (
                  <p className="mt-1 text-slate-500">{rule.antecedents_named}</p>
                )}
              </div>
              <div>
                <p className="font-medium text-navy-900">Consequents</p>
                <p className="text-slate-600">{rule.consequents.join(", ")}</p>
                {rule.consequents_named && (
                  <p className="mt-1 text-slate-500">{rule.consequents_named}</p>
                )}
              </div>
              <div className="md:col-span-2">
                <p className="font-medium text-navy-900">Metrics</p>
                <div className="mt-1 flex flex-wrap gap-x-6 gap-y-1 text-slate-600">
                  <span>support {fmt(rule.support, 6)}</span>
                  <span>confidence {fmt(rule.confidence, 4)}</span>
                  <span>lift {fmt(rule.lift, 4)}</span>
                  <span>leverage {fmt(rule.leverage, 6)}</span>
                  <span>conviction {fmt(rule.conviction, 4)}</span>
                  <span>support_count {rule.support_count}</span>
                  <span>rule_id <code className="text-[10px]">{rule.rule_id}</code></span>
                </div>
                <p className="mt-2 text-slate-400">
                  Co-occurrence pattern only — not a causal or diagnostic relationship.
                </p>
              </div>
            </div>
          </TableCell>
        </TableRow>
      )}
    </>
  );
}
