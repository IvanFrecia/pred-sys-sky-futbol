"use client";

import { Lang, t } from "@/lib/i18n";
import { cn } from "@/lib/cn";

/** Horizontal bar — instant scan */
export function HBar({
  label,
  value,
  max = 1,
  color = "bg-cyan-400",
  suffix = "",
  format,
}: {
  label: string;
  value: number;
  max?: number;
  color?: string;
  suffix?: string;
  format?: (v: number) => string;
}) {
  const pct = Math.max(0, Math.min(100, (value / (max || 1)) * 100));
  const text = format ? format(value) : `${value.toFixed(2)}${suffix}`;
  return (
    <div className="space-y-1">
      <div className="flex justify-between gap-2 text-xs">
        <span className="truncate text-slate-300">{label}</span>
        <span className="shrink-0 font-mono font-semibold text-white">{text}</span>
      </div>
      <div className="h-2.5 overflow-hidden rounded-full bg-white/10">
        <div
          className={cn("h-full rounded-full transition-all duration-500", color)}
          style={{ width: `${pct}%` }}
        />
      </div>
    </div>
  );
}

/** Big number tile — feels smart at a glance */
export function StatTile({
  label,
  value,
  hint,
  accent = "text-cyan-300",
}: {
  label: string;
  value: string;
  hint?: string;
  accent?: string;
}) {
  return (
    <div className="rounded-lg border border-white/10 bg-white/5 p-3 text-center">
      <div className="text-[11px] uppercase tracking-wide text-slate-400">{label}</div>
      <div className={cn("mt-1 text-2xl font-bold tabular-nums", accent)}>{value}</div>
      {hint ? <div className="mt-0.5 text-[10px] text-slate-500">{hint}</div> : null}
    </div>
  );
}

export function SimpleTable({
  headers,
  rows,
}: {
  headers: string[];
  rows: (string | number)[][];
}) {
  return (
    <div className="overflow-x-auto rounded-lg border border-white/10">
      <table className="w-full min-w-[280px] border-collapse text-left text-xs">
        <thead>
          <tr className="bg-cyan-500/10 text-cyan-100">
            {headers.map((h) => (
              <th key={h} className="border-b border-white/10 px-2.5 py-2 font-semibold">
                {h}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row, i) => (
            <tr key={i} className={i % 2 ? "bg-white/[0.03]" : ""}>
              {row.map((cell, j) => (
                <td
                  key={j}
                  className={cn(
                    "border-b border-white/5 px-2.5 py-1.5 text-slate-200",
                    j > 0 && "font-mono tabular-nums",
                  )}
                >
                  {cell}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

/** Side-by-side team bars for F / M / R */
export function TeamCompareChart({
  lang,
  esp,
  arg,
}: {
  lang: Lang;
  esp?: { mean_F?: number; mean_M?: number; mean_R?: number; mean_E?: number; highest_R?: string };
  arg?: { mean_F?: number; mean_M?: number; mean_R?: number; mean_E?: number; highest_R?: string };
}) {
  const metrics: { key: "mean_F" | "mean_E" | "mean_M" | "mean_R"; label: string; colorE: string; colorA: string }[] = [
    { key: "mean_F", label: t(lang, "fitness"), colorE: "bg-red-400", colorA: "bg-sky-400" },
    { key: "mean_E", label: t(lang, "experience"), colorE: "bg-red-400/80", colorA: "bg-sky-400/80" },
    { key: "mean_M", label: t(lang, "manage"), colorE: "bg-amber-400", colorA: "bg-amber-300" },
    { key: "mean_R", label: t(lang, "ready"), colorE: "bg-emerald-400", colorA: "bg-emerald-300" },
  ];

  return (
    <div className="space-y-4">
      <div className="flex gap-4 text-xs text-slate-400">
        <span className="inline-flex items-center gap-1.5">
          <span className="h-2 w-2 rounded-full bg-red-400" /> {t(lang, "spain")}
        </span>
        <span className="inline-flex items-center gap-1.5">
          <span className="h-2 w-2 rounded-full bg-sky-400" /> {t(lang, "argentina")}
        </span>
      </div>
      {metrics.map((m) => {
        const ev = Number(esp?.[m.key] ?? 0);
        const av = Number(arg?.[m.key] ?? 0);
        return (
          <div key={m.key} className="space-y-1">
            <div className="text-xs font-medium text-slate-300">{m.label}</div>
            <div className="flex items-center gap-2">
              <span className="w-10 text-right font-mono text-[11px] text-red-200">
                {(ev * 100).toFixed(0)}
              </span>
              <div className="flex h-3 flex-1 overflow-hidden rounded-full bg-white/10">
                <div
                  className={cn("h-full transition-all", m.colorE)}
                  style={{ width: `${ev * 100}%` }}
                />
              </div>
            </div>
            <div className="flex items-center gap-2">
              <span className="w-10 text-right font-mono text-[11px] text-sky-200">
                {(av * 100).toFixed(0)}
              </span>
              <div className="flex h-3 flex-1 overflow-hidden rounded-full bg-white/10">
                <div
                  className={cn("h-full transition-all", m.colorA)}
                  style={{ width: `${av * 100}%` }}
                />
              </div>
            </div>
          </div>
        );
      })}
      {(esp?.highest_R || arg?.highest_R) && (
        <p className="text-[11px] text-slate-500">
          {t(lang, "spain")}: {esp?.highest_R ?? "—"} · {t(lang, "argentina")}: {arg?.highest_R ?? "—"}
        </p>
      )}
    </div>
  );
}

/** Donut-ish win chance from two probs */
export function WinSplitVisual({
  lang,
  pEsp,
  pArg,
}: {
  lang: Lang;
  pEsp: number;
  pArg: number;
}) {
  const e = Math.round(pEsp * 100);
  const a = Math.round(pArg * 100);
  return (
    <div className="space-y-3">
      <div className="flex h-4 w-full overflow-hidden rounded-full shadow-inner shadow-black/40">
        <div
          className="bg-gradient-to-r from-red-500 to-red-400 transition-all"
          style={{ width: `${e}%` }}
          title={`${t(lang, "spain")} ${e}%`}
        />
        <div
          className="bg-gradient-to-r from-sky-400 to-sky-500 transition-all"
          style={{ width: `${a}%` }}
          title={`${t(lang, "argentina")} ${a}%`}
        />
      </div>
      <div className="grid grid-cols-2 gap-2 text-center">
        <div className="rounded-lg bg-red-500/15 p-2">
          <div className="text-2xl font-bold text-red-200">{e}%</div>
          <div className="text-xs text-red-100/80">{t(lang, "spain")}</div>
        </div>
        <div className="rounded-lg bg-sky-500/15 p-2">
          <div className="text-2xl font-bold text-sky-200">{a}%</div>
          <div className="text-xs text-sky-100/80">{t(lang, "argentina")}</div>
        </div>
      </div>
    </div>
  );
}

/** Radar-lite: 6 scores as bars for one player */
export function PlayerScoreBars({
  lang,
  scores,
}: {
  lang: Lang;
  scores: { F?: number; E?: number; L?: number; C?: number; M?: number; R?: number };
}) {
  const items = [
    { k: "F", label: t(lang, "fitness"), v: scores.F ?? 0, c: "bg-emerald-400" },
    { k: "E", label: t(lang, "experience"), v: scores.E ?? 0, c: "bg-blue-400" },
    { k: "L", label: t(lang, "leadership"), v: scores.L ?? 0, c: "bg-violet-400" },
    { k: "C", label: t(lang, "confidence"), v: scores.C ?? 0, c: "bg-amber-400" },
    { k: "M", label: t(lang, "manage"), v: scores.M ?? 0, c: "bg-pink-400" },
    { k: "R", label: t(lang, "ready"), v: scores.R ?? 0, c: "bg-cyan-400" },
  ];
  return (
    <div className="space-y-2">
      {items.map((it) => (
        <HBar
          key={it.k}
          label={it.label}
          value={it.v}
          max={1}
          color={it.c}
          format={(v) => v.toFixed(2)}
        />
      ))}
    </div>
  );
}

export function TokensHumanPanel({
  lang,
  mp,
  showRaw,
  onToggleRaw,
  raw,
}: {
  lang: Lang;
  mp?: Record<string, unknown> | null;
  showRaw: boolean;
  onToggleRaw: () => void;
  raw: unknown;
}) {
  if (!mp) {
    return <p className="text-sm text-slate-400">{t(lang, "emptyReports")}</p>;
  }
  const rows: (string | number)[][] = [
    ["1", String(mp.depth_1 ?? "—"), "—"],
    ["2", String(mp.depth_2 ?? "—"), "—"],
    ["3", String(mp.depth_3 ?? "—"), "—"],
  ];
  const greedyP = Number(mp.greedy_p_joint ?? 0);
  const mapP = Number(mp.global_map_p_joint ?? 0);

  return (
    <div className="space-y-3">
      <div className="grid grid-cols-2 gap-2">
        <StatTile
          label={t(lang, "jointP")}
          value={`${(greedyP * 100).toFixed(1)}%`}
          hint="greedy path"
          accent="text-cyan-300"
        />
        <StatTile
          label="MAP joint"
          value={`${(mapP * 100).toFixed(1)}%`}
          hint="global max"
          accent="text-violet-300"
        />
      </div>
      <div>
        <div className="mb-1 text-xs text-slate-400">{t(lang, "tokenPath")} (greedy)</div>
        <div className="rounded-md bg-cyan-500/10 px-2 py-1.5 font-mono text-xs text-cyan-100">
          {String(mp.greedy_chain ?? "—")}
        </div>
      </div>
      <div>
        <div className="mb-1 text-xs text-slate-400">MAP</div>
        <div className="rounded-md bg-violet-500/10 px-2 py-1.5 font-mono text-xs text-violet-100">
          {String(mp.global_map_chain ?? "—")}
        </div>
      </div>
      <HBar
        label={t(lang, "revenuePath") + " (greedy)"}
        value={Number(mp.greedy_revenue_path_index ?? 0)}
        max={300}
        color="bg-emerald-400"
        format={(v) => v.toFixed(1)}
      />
      <HBar
        label={t(lang, "revenuePath") + " (MAP)"}
        value={Number(mp.global_map_revenue_path_index ?? 0)}
        max={300}
        color="bg-amber-400"
        format={(v) => v.toFixed(1)}
      />
      <SimpleTable headers={[t(lang, "depth"), t(lang, "token"), "—"]} rows={rows} />
      <button
        type="button"
        onClick={onToggleRaw}
        className="text-[11px] text-slate-500 underline-offset-2 hover:text-slate-300 hover:underline"
      >
        {showRaw ? t(lang, "hideRawJson") : t(lang, "showRawJson")}
      </button>
      {showRaw && (
        <pre className="max-h-40 overflow-auto rounded bg-black/50 p-2 text-[10px] text-slate-400">
          {JSON.stringify(raw, null, 2)}
        </pre>
      )}
    </div>
  );
}

export function CommercialHumanPanel({
  lang,
  headline,
  teamE,
  showRaw,
  onToggleRaw,
}: {
  lang: Lang;
  headline?: Record<string, string> | null;
  teamE?: Record<string, number | string> | null;
  showRaw: boolean;
  onToggleRaw: () => void;
}) {
  const esp = Number(teamE?.ESP ?? 0);
  const arg = Number(teamE?.ARG ?? 0);
  const max = Math.max(esp, arg, 1);

  const hlRows: (string | number)[][] = headline
    ? [
        [t(lang, "highestPressure"), headline.highest_pressure_spectrum ?? "—"],
        [t(lang, "highestMass"), headline.highest_pressure_mass_usd ?? "—"],
        [t(lang, "highestMv"), headline.highest_transfer_mv ?? "—"],
        [t(lang, "highestUpside"), headline.highest_upside_usd ?? "—"],
        [t(lang, "primaryPair"), headline.primary_rival_pair ?? "—"],
      ]
    : [];

  return (
    <div className="space-y-3">
      <div className="grid grid-cols-2 gap-2">
        <StatTile
          label={`${t(lang, "spain")} E[$M]`}
          value={esp.toFixed(1)}
          accent="text-red-300"
        />
        <StatTile
          label={`${t(lang, "argentina")} E[$M]`}
          value={arg.toFixed(1)}
          accent="text-sky-300"
        />
      </div>
      <HBar label={t(lang, "spain")} value={esp} max={max} color="bg-red-400" format={(v) => `$${v.toFixed(1)}M`} />
      <HBar label={t(lang, "argentina")} value={arg} max={max} color="bg-sky-400" format={(v) => `$${v.toFixed(1)}M`} />
      {hlRows.length > 0 && (
        <>
          <div className="text-xs font-medium text-slate-400">{t(lang, "commercialHeadline")}</div>
          <SimpleTable
            headers={[lang === "es" ? "Métrica" : "Metric", lang === "es" ? "Quién" : "Who"]}
            rows={hlRows}
          />
        </>
      )}
      <button
        type="button"
        onClick={onToggleRaw}
        className="text-[11px] text-slate-500 underline-offset-2 hover:text-slate-300 hover:underline"
      >
        {showRaw ? t(lang, "hideRawJson") : t(lang, "showRawJson")}
      </button>
      {showRaw && (
        <pre className="max-h-40 overflow-auto rounded bg-black/50 p-2 text-[10px] text-slate-400">
          {JSON.stringify({ headline, teamE }, null, 2)}
        </pre>
      )}
    </div>
  );
}
