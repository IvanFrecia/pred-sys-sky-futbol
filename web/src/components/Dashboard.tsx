"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useEffect, useMemo, useState } from "react";
import {
  Activity,
  Bot,
  Loader2,
  Play,
  RefreshCw,
  Sparkles,
  Terminal,
  AlertCircle,
  CheckCircle2,
  FileDown,
} from "lucide-react";
import {
  AudienceLevel,
  Lang,
  defaultGrokQuestion,
  t,
} from "@/lib/i18n";
import { LevelSwitcher } from "./LevelSwitcher";
import { LangSwitcher } from "./LangSwitcher";
import { MarkdownView } from "./MarkdownView";
import {
  CommercialHumanPanel,
  PlayerScoreBars,
  TeamCompareChart,
  TokensHumanPanel,
  WinSplitVisual,
} from "./HumanCharts";
import { cn } from "@/lib/cn";

type KidSummary = {
  title: string;
  favorite: string;
  favorite_pct: string;
  underdog: string;
  underdog_pct: string;
  story: string;
  star_tip: string;
};

type Dash = {
  ts_utc: string;
  project_root: string;
  predictions: { predictions?: Record<string, number>; selected?: string } | null;
  tokens: {
    most_probable_next_token?: Record<string, unknown>;
    [key: string]: unknown;
  } | null;
  stars: {
    headline?: Record<string, string>;
    team_expected_commercial_usd_m?: Record<string, number | string>;
  } | null;
  context: {
    sample_corr_starters?: Record<string, number>;
    team?: Record<
      string,
      {
        mean_R?: number;
        mean_F?: number;
        mean_M?: number;
        mean_E?: number;
        highest_R?: string;
        highest_M?: string;
        lowest_F?: string;
      }
    >;
    key_pairs?: {
      messi_vs_yamal_context?: Record<
        string,
        {
          F?: number;
          E?: number;
          L?: number;
          C?: number;
          M?: number;
          R?: number;
          archetype?: string;
        }
      >;
    };
  } | null;
  status: { pct_complete?: number; current?: string; remaining_hours?: number } | null;
  kid_summary: KidSummary;
  kid_summary_i18n: { en: KidSummary; es: KidSummary };
  markdown: Record<string, string | null>;
};

const CLI_CMDS = [
  "status",
  "snapshot",
  "predict",
  "report",
  "tokens",
  "stars",
  "context",
  "players",
  "pdf",
  "run",
] as const;

function readStoredLang(): Lang {
  if (typeof window === "undefined") return "en";
  const v = window.localStorage.getItem("pred_sky_lang");
  return v === "es" ? "es" : "en";
}

function readStoredLevel(): AudienceLevel {
  if (typeof window === "undefined") return "fan";
  const v = window.localStorage.getItem("pred_sky_level");
  if (v === "kid" || v === "fan" || v === "analyst" || v === "scientist") return v;
  return "fan";
}

async function fetchDash(lang: Lang): Promise<Dash> {
  const r = await fetch(`/api/dashboard?lang=${lang}`, { cache: "no-store" });
  if (!r.ok) throw new Error(await r.text());
  return r.json();
}

export function Dashboard() {
  const qc = useQueryClient();
  const [lang, setLang] = useState<Lang>("en");
  const [level, setLevel] = useState<AudienceLevel>("fan");
  const [hydrated, setHydrated] = useState(false);
  const [tab, setTab] = useState<"overview" | "docs" | "cli" | "grok">("overview");
  const [docKey, setDocKey] = useState("final_context");
  const [cliOut, setCliOut] = useState("");
  const [cliStatus, setCliStatus] = useState<"idle" | "ok" | "err">("idle");
  const [grokQ, setGrokQ] = useState(defaultGrokQuestion("en"));
  const [grokOut, setGrokOut] = useState("");
  const [showRawTokens, setShowRawTokens] = useState(false);
  const [showRawStars, setShowRawStars] = useState(false);
  const [showRawTeam, setShowRawTeam] = useState(false);
  const [pdfBusy, setPdfBusy] = useState(false);
  const [pdfMsg, setPdfMsg] = useState("");

  useEffect(() => {
    const L = readStoredLang();
    const lev = readStoredLevel();
    setLang(L);
    setLevel(lev);
    setGrokQ(defaultGrokQuestion(L));
    setHydrated(true);
    document.documentElement.lang = L;
  }, []);

  useEffect(() => {
    if (!hydrated) return;
    window.localStorage.setItem("pred_sky_lang", lang);
    document.documentElement.lang = lang;
  }, [lang, hydrated]);

  useEffect(() => {
    if (!hydrated) return;
    window.localStorage.setItem("pred_sky_level", level);
  }, [level, hydrated]);

  const onLang = (L: Lang) => {
    setLang(L);
    setGrokQ((q) => {
      // Only auto-swap if still a default prompt
      if (
        q === defaultGrokQuestion("en") ||
        q === defaultGrokQuestion("es") ||
        !q.trim()
      ) {
        return defaultGrokQuestion(L);
      }
      return q;
    });
  };

  const q = useQuery({
    queryKey: ["dashboard", lang],
    queryFn: () => fetchDash(lang),
    enabled: hydrated,
  });

  const downloadPdf = async () => {
    setPdfBusy(true);
    setPdfMsg(t(lang, "downloadingPdf"));
    try {
      const r = await fetch(`/api/report/pdf?lang=${lang}`, { cache: "no-store" });
      if (!r.ok) {
        const err = await r.json().catch(() => ({}));
        throw new Error((err as { error?: string }).error || t(lang, "pdfError"));
      }
      const blob = await r.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `Pred_sys_sKy_full_report_${lang}_${new Date().toISOString().slice(0, 10)}.pdf`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
      setPdfMsg("");
    } catch (e) {
      setPdfMsg(e instanceof Error ? e.message : t(lang, "pdfError"));
    } finally {
      setPdfBusy(false);
    }
  };

  const cliMut = useMutation({
    mutationFn: async (command: string) => {
      const r = await fetch("/api/cli", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ command, lang }),
      });
      const j = await r.json();
      if (!r.ok) throw new Error(j.error || "CLI failed");
      return j as { command: string; stdout: string; stderr: string; code: number };
    },
    onSuccess: (data) => {
      setCliStatus(data.code === 0 ? "ok" : "err");
      setCliOut(
        `$ ${data.command}\nexit=${data.code}\n\n${data.stdout}${
          data.stderr ? "\n--- stderr ---\n" + data.stderr : ""
        }`,
      );
      qc.invalidateQueries({ queryKey: ["dashboard"] });
    },
    onError: (e: Error) => {
      setCliStatus("err");
      setCliOut(`Error: ${e.message}`);
    },
  });

  const grokMut = useMutation({
    mutationFn: async () => {
      const r = await fetch("/api/grok", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: grokQ, level, lang }),
      });
      const j = await r.json();
      if (!r.ok) throw new Error(j.error || "Grok failed");
      return j as { answer: string; command: string; code: number; stderr?: string };
    },
    onSuccess: (data) => {
      setGrokOut(
        data.answer ||
          data.stderr ||
          `(empty · exit ${data.code})\n\n${data.command}`,
      );
    },
    onError: (e: Error) => setGrokOut(`Error: ${e.message}`),
  });

  const p = q.data?.predictions?.predictions;
  const pair = q.data?.context?.key_pairs?.messi_vs_yamal_context;
  const corr = q.data?.context?.sample_corr_starters;
  const kid =
    q.data?.kid_summary_i18n?.[lang] || q.data?.kid_summary;

  const docSource = useMemo(() => {
    if (!q.data) return "";
    return q.data.markdown[docKey] || t(lang, "emptyReports");
  }, [q.data, docKey, lang]);

  const tabs = [
    ["overview", t(lang, "tabOverview")],
    ["docs", t(lang, "tabDocs")],
    ["cli", t(lang, "tabCli")],
    ["grok", t(lang, "tabGrok")],
  ] as const;

  const docs = [
    ["final_context", t(lang, "docFinalContext")],
    ["core_idea", t(lang, "docCoreIdea")],
    ["token_forecast", t(lang, "docTokens")],
    ["star_spectrum", t(lang, "docStars")],
    ["live_report", t(lang, "docLive")],
  ] as const;

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
      <a
        href="#main"
        className="sr-only focus:not-sr-only focus:absolute focus:left-4 focus:top-4 focus:z-50 focus:rounded-md focus:bg-cyan-500 focus:px-3 focus:py-2 focus:text-slate-900"
      >
        {t(lang, "skipToMain")}
      </a>

      <header className="sticky top-0 z-20 border-b border-white/10 bg-slate-900/90 backdrop-blur">
        <div className="mx-auto flex max-w-6xl flex-col gap-3 px-4 py-4 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <div className="flex items-center gap-2">
              <Sparkles className="h-5 w-5 text-cyan-400" aria-hidden />
              <h1 className="text-lg font-semibold tracking-tight">{t(lang, "appTitle")}</h1>
            </div>
            <p className="mt-0.5 text-xs text-slate-400">{t(lang, "appSubtitle")}</p>
          </div>
          <div className="flex flex-wrap items-center gap-3">
            <LangSwitcher value={lang} onChange={onLang} />
            <LevelSwitcher lang={lang} value={level} onChange={setLevel} />
          </div>
        </div>

        <div className="mx-auto flex max-w-6xl flex-wrap items-center gap-2 px-4 pb-3">
          <nav aria-label={t(lang, "a11yNav")} className="flex flex-wrap gap-2">
            {tabs.map(([id, label]) => (
              <button
                key={id}
                type="button"
                onClick={() => setTab(id)}
                aria-current={tab === id ? "page" : undefined}
                className={cn(
                  "rounded-md px-3 py-1.5 text-sm focus:outline-none focus-visible:ring-2 focus-visible:ring-cyan-400",
                  tab === id ? "bg-white/15 text-white" : "text-slate-400 hover:text-white",
                )}
              >
                {label}
              </button>
            ))}
          </nav>
          <button
            type="button"
            onClick={() => void downloadPdf()}
            disabled={pdfBusy}
            className="ml-auto inline-flex items-center gap-1.5 rounded-md border border-cyan-400/40 bg-cyan-500/15 px-2.5 py-1 text-xs font-medium text-cyan-100 hover:bg-cyan-500/25 focus:outline-none focus-visible:ring-2 focus-visible:ring-cyan-400 disabled:opacity-50"
            title={t(lang, "pdfHint")}
            aria-label={t(lang, "downloadPdf")}
          >
            {pdfBusy ? (
              <Loader2 className="h-3.5 w-3.5 animate-spin" />
            ) : (
              <FileDown className="h-3.5 w-3.5" />
            )}
            {pdfBusy ? t(lang, "downloadingPdf") : t(lang, "downloadPdf")}
          </button>
          <button
            type="button"
            onClick={() => q.refetch()}
            className="inline-flex items-center gap-1 rounded-md border border-white/10 px-2 py-1 text-xs text-slate-300 hover:bg-white/5 focus:outline-none focus-visible:ring-2 focus-visible:ring-cyan-400"
            aria-label={t(lang, "refresh")}
          >
            <RefreshCw className={cn("h-3.5 w-3.5", q.isFetching && "animate-spin")} />
            {t(lang, "refresh")}
          </button>
        </div>
        {pdfMsg ? (
          <p className="mx-auto max-w-6xl px-4 pb-2 text-xs text-amber-200/90" role="status">
            {pdfMsg}
          </p>
        ) : null}
      </header>

      <main id="main" className="mx-auto max-w-6xl space-y-6 px-4 py-6" tabIndex={-1}>
        {!hydrated || q.isLoading ? (
          <div className="flex items-center gap-2 text-slate-400" role="status" aria-live="polite">
            <Loader2 className="h-4 w-4 animate-spin" /> {t(lang, "loading")}
          </div>
        ) : null}

        {q.error && (
          <div
            className="rounded-lg border border-rose-500/40 bg-rose-500/10 p-4 text-sm text-rose-100"
            role="alert"
          >
            <div className="flex items-start gap-2">
              <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
              <div>
                <p className="font-medium">{t(lang, "loadError")}</p>
                <p className="mt-1 text-xs opacity-80">{(q.error as Error).message}</p>
                <button
                  type="button"
                  onClick={() => q.refetch()}
                  className="mt-3 rounded-md bg-rose-500/20 px-3 py-1.5 text-xs font-medium hover:bg-rose-500/30"
                >
                  {t(lang, "retry")}
                </button>
              </div>
            </div>
          </div>
        )}

        {q.data && tab === "overview" && kid && (
          <>
            <section aria-label={t(lang, "tasksTitle")} className="rounded-xl border border-white/10 bg-slate-900/40 p-3">
              <h2 className="text-xs font-semibold uppercase tracking-wide text-slate-400">
                {t(lang, "tasksTitle")}
              </h2>
              <ol className="mt-2 grid gap-1 text-sm text-slate-300 sm:grid-cols-2">
                <li>1. {t(lang, "task1")}</li>
                <li>2. {t(lang, "task2")}</li>
                <li>3. {t(lang, "task3")}</li>
                <li>4. {t(lang, "task4")}</li>
              </ol>
              <div className="mt-3 flex flex-wrap gap-2">
                <span className="text-xs text-slate-500">{t(lang, "quickActions")}:</span>
                <button
                  type="button"
                  className="rounded-md border border-white/10 px-2 py-1 text-xs hover:bg-white/5"
                  onClick={() => setTab("docs")}
                >
                  {t(lang, "openDocs")}
                </button>
                <button
                  type="button"
                  className="rounded-md border border-white/10 px-2 py-1 text-xs hover:bg-white/5"
                  onClick={() => {
                    setTab("grok");
                    setGrokQ(defaultGrokQuestion(lang));
                  }}
                >
                  {t(lang, "askAboutStars")}
                </button>
                <button
                  type="button"
                  className="rounded-md border border-emerald-500/30 px-2 py-1 text-xs text-emerald-100 hover:bg-emerald-500/10"
                  onClick={() => {
                    setTab("cli");
                    cliMut.mutate("status");
                  }}
                >
                  CLI status
                </button>
              </div>
            </section>

            <section className="grid gap-4 md:grid-cols-3">
              <Card className="md:col-span-2">
                <h2 className="text-base font-semibold text-cyan-100">{kid.title}</h2>
                <div className="mt-2 flex flex-wrap gap-2 text-xs">
                  <span className="rounded-full bg-cyan-500/15 px-2 py-0.5 text-cyan-100">
                    {t(lang, "favorite")}: {kid.favorite} ({kid.favorite_pct} {t(lang, "pctChance")})
                  </span>
                  <span className="rounded-full bg-white/10 px-2 py-0.5 text-slate-200">
                    {t(lang, "underdog")}: {kid.underdog} ({kid.underdog_pct})
                  </span>
                </div>
                {level === "kid" ? (
                  <div className="mt-3 space-y-2 text-sm leading-relaxed text-slate-200">
                    <p>
                      {lang === "es" ? (
                        <>
                          Piensa en dos equipos geniales en la final. La computadora dice que{" "}
                          <strong className="text-white">{kid.favorite}</strong> tiene cerca de un{" "}
                          <strong className="text-cyan-300">{kid.favorite_pct}</strong> de chances —
                          como un lado un poquito más pesado del sube y baja.
                        </>
                      ) : (
                        <>
                          Think of two great teams in a championship game. Our computer says{" "}
                          <strong className="text-white">{kid.favorite}</strong> has about a{" "}
                          <strong className="text-cyan-300">{kid.favorite_pct}</strong> chance to win
                          the cup — like a slightly heavier side of a seesaw.
                        </>
                      )}
                    </p>
                    <p>{kid.story}</p>
                    <p className="rounded-md border border-amber-400/20 bg-amber-500/10 p-2 text-amber-100">
                      ⭐ {kid.star_tip}
                    </p>
                  </div>
                ) : (
                  <div className="mt-3 space-y-2 text-sm text-slate-200">
                    <p>{kid.story}</p>
                    <p className="text-slate-400">{kid.star_tip}</p>
                  </div>
                )}
              </Card>
              <Card>
                <div className="text-xs uppercase tracking-wide text-slate-400">
                  {t(lang, "liftTitle")}
                </div>
                <div className="mt-3">
                  <WinSplitVisual
                    lang={lang}
                    pEsp={p?.p_lift_a ?? 0}
                    pArg={p?.p_lift_b ?? 0}
                  />
                </div>
                {(level === "analyst" || level === "scientist") && (
                  <div className="mt-4 space-y-2 border-t border-white/10 pt-3">
                    <div className="text-xs font-medium text-slate-300">{t(lang, "ninety")}</div>
                    <ProbBar label={t(lang, "spain")} p={p?.p_90_a ?? 0} color="bg-red-400/80" />
                    <ProbBar label={t(lang, "draw")} p={p?.p_90_d ?? 0} color="bg-slate-400" />
                    <ProbBar label={t(lang, "argentina")} p={p?.p_90_b ?? 0} color="bg-sky-400/80" />
                  </div>
                )}
              </Card>
            </section>

            <p className="text-[11px] text-slate-500">{t(lang, "humanReadableNote")}</p>

            {pair && level !== "kid" && (
              <section>
                <h3 className="mb-2 text-sm font-medium text-slate-300">
                  {t(lang, "messiYamalTitle")}
                </h3>
                <div className="grid gap-3 md:grid-cols-2">
                  {(["Messi", "Yamal"] as const).map((name) => {
                    const row = pair[name];
                    if (!row) return null;
                    return (
                      <Card key={name}>
                        <div className="flex items-baseline justify-between gap-2">
                          <h4 className="font-semibold">{name}</h4>
                          <span className="rounded-full bg-white/10 px-2 py-0.5 text-[10px] text-slate-300">
                            {row.archetype}
                          </span>
                        </div>
                        <div className="mt-3">
                          <PlayerScoreBars lang={lang} scores={row} />
                        </div>
                        {level === "scientist" && (
                          <p className="mt-2 text-[11px] text-slate-500">
                            {t(lang, "scientistHint")}
                          </p>
                        )}
                      </Card>
                    );
                  })}
                </div>
              </section>
            )}

            {pair && level === "kid" && (
              <Card>
                <h3 className="font-semibold text-amber-100">{t(lang, "starsTitle")}</h3>
                <p className="mt-2 text-sm text-slate-200">{t(lang, "kidStars")}</p>
                <div className="mt-4 grid gap-3 sm:grid-cols-2">
                  {(["Messi", "Yamal"] as const).map((name) => {
                    const row = pair[name];
                    if (!row) return null;
                    const rPct = Math.round(100 * (row.R ?? 0));
                    return (
                      <div key={name} className="rounded-lg bg-white/5 p-3">
                        <div className="text-sm font-medium">{name}</div>
                        <div className="mt-1 text-2xl font-bold text-amber-200">{rPct}</div>
                        <div className="text-[11px] text-slate-400">
                          {lang === "es" ? "listo para la final (0–100)" : "ready for final (0–100)"}
                        </div>
                        <div className="mt-2 h-2 overflow-hidden rounded-full bg-white/10">
                          <div
                            className="h-full rounded-full bg-amber-400"
                            style={{ width: `${rPct}%` }}
                          />
                        </div>
                      </div>
                    );
                  })}
                </div>
              </Card>
            )}

            {(level === "fan" || level === "analyst" || level === "scientist") &&
              q.data.context?.team && (
                <Card>
                  <h3 className="mb-3 text-sm font-medium text-slate-300">
                    {t(lang, "teamRTitle")}
                  </h3>
                  <TeamCompareChart
                    lang={lang}
                    esp={q.data.context.team.ESP}
                    arg={q.data.context.team.ARG}
                  />
                </Card>
              )}

            {(level === "analyst" || level === "scientist") && (
              <section className="grid gap-3 md:grid-cols-2">
                <Card>
                  <h3 className="mb-3 text-sm font-medium text-slate-300">
                    {t(lang, "tokensTitle")}
                  </h3>
                  <TokensHumanPanel
                    lang={lang}
                    mp={q.data.tokens?.most_probable_next_token}
                    showRaw={showRawTokens}
                    onToggleRaw={() => setShowRawTokens((v) => !v)}
                    raw={q.data.tokens?.most_probable_next_token}
                  />
                </Card>
                <Card>
                  <h3 className="mb-3 text-sm font-medium text-slate-300">
                    {t(lang, "commercialTitle")}
                  </h3>
                  <CommercialHumanPanel
                    lang={lang}
                    headline={q.data.stars?.headline}
                    teamE={q.data.stars?.team_expected_commercial_usd_m}
                    showRaw={showRawStars}
                    onToggleRaw={() => setShowRawStars((v) => !v)}
                  />
                </Card>
              </section>
            )}

            {level === "scientist" && (
              <section className="space-y-3">
                <Card>
                  <h3 className="text-sm font-medium text-violet-200">{t(lang, "corrTitle")}</h3>
                  <div className="mt-3 space-y-2">
                    {(
                      [
                        ["corr(F,E)", corr?.["corr(F,E)"], "bg-rose-400"],
                        ["corr(F,L)", corr?.["corr(F,L)"], "bg-slate-400"],
                        ["corr(L,M)", corr?.["corr(L,M)"], "bg-emerald-400"],
                        ["corr(S,P)", corr?.["corr(S,P)"], "bg-amber-400"],
                        ["corr(M,R)", corr?.["corr(M,R)"], "bg-cyan-400"],
                        ["corr(F,R)", corr?.["corr(F,R)"], "bg-violet-400"],
                      ] as const
                    ).map(([k, v, color]) => {
                      const n = typeof v === "number" ? v : 0;
                      const pct = ((n + 1) / 2) * 100; // map [-1,1] → bar
                      return (
                        <div key={k} className="space-y-0.5">
                          <div className="flex justify-between text-xs">
                            <span className="text-violet-200/90">{k}</span>
                            <span className="font-mono text-white">
                              {typeof v === "number" ? v.toFixed(3) : "—"}
                            </span>
                          </div>
                          <div className="relative h-2 rounded-full bg-white/10">
                            <div className="absolute left-1/2 top-0 h-full w-px bg-white/30" />
                            <div
                              className={cn("absolute top-0 h-full rounded-full", color)}
                              style={{
                                left: n >= 0 ? "50%" : `${pct}%`,
                                width: `${Math.abs(n) * 50}%`,
                              }}
                            />
                          </div>
                        </div>
                      );
                    })}
                  </div>
                  <p className="mt-3 text-[11px] text-slate-500">{t(lang, "transparencyNote")}</p>
                  <button
                    type="button"
                    onClick={() => setShowRawTeam((v) => !v)}
                    className="mt-2 text-[11px] text-slate-500 underline-offset-2 hover:underline"
                  >
                    {showRawTeam ? t(lang, "hideRawJson") : t(lang, "showRawJson")}
                  </button>
                  {showRawTeam && (
                    <pre className="mt-2 max-h-40 overflow-auto rounded bg-black/50 p-2 text-[10px] text-slate-400">
                      {JSON.stringify(q.data.context?.team ?? {}, null, 2)}
                    </pre>
                  )}
                </Card>
              </section>
            )}

            <p className="text-[11px] text-slate-500">
              {t(lang, "dataAsOf")} {q.data.ts_utc}
              {q.data.status?.current
                ? ` · ${t(lang, "statusLabel")}: ${q.data.status.current}`
                : ""}
            </p>
          </>
        )}

        {q.data && tab === "docs" && (
          <section className="space-y-3">
            <p className="text-sm text-slate-400">{t(lang, "docsHelp")}</p>
            <div className="flex flex-wrap gap-2" role="tablist" aria-label={t(lang, "tabDocs")}>
              {docs.map(([k, lab]) => (
                <button
                  key={k}
                  type="button"
                  role="tab"
                  aria-selected={docKey === k}
                  onClick={() => setDocKey(k)}
                  className={cn(
                    "rounded-md border px-2 py-1 text-xs focus:outline-none focus-visible:ring-2 focus-visible:ring-cyan-400",
                    docKey === k
                      ? "border-cyan-400/50 bg-cyan-500/15 text-cyan-100"
                      : "border-white/10 text-slate-400",
                  )}
                >
                  {lab}
                </button>
              ))}
            </div>
            <Card className="max-h-[70vh] overflow-auto">
              <MarkdownView source={docSource} />
            </Card>
          </section>
        )}

        {tab === "cli" && (
          <section className="space-y-3">
            <Card>
              <div className="flex items-center gap-2 text-sm font-medium">
                <Terminal className="h-4 w-4 text-emerald-400" aria-hidden />
                {t(lang, "cliTitle")}
              </div>
              <p className="mt-1 text-xs text-slate-400">{t(lang, "cliHelp")}</p>
              <div className="mt-3 flex flex-wrap gap-2">
                {CLI_CMDS.map((c) => (
                  <button
                    key={c}
                    type="button"
                    disabled={cliMut.isPending}
                    onClick={() => cliMut.mutate(c)}
                    className="inline-flex items-center gap-1 rounded-md border border-emerald-500/30 bg-emerald-500/10 px-2.5 py-1.5 text-xs text-emerald-100 hover:bg-emerald-500/20 focus:outline-none focus-visible:ring-2 focus-visible:ring-emerald-400 disabled:opacity-50"
                  >
                    {cliMut.isPending ? (
                      <Loader2 className="h-3 w-3 animate-spin" />
                    ) : (
                      <Play className="h-3 w-3" />
                    )}
                    {c}
                  </button>
                ))}
              </div>
              {cliStatus !== "idle" && (
                <div
                  className={cn(
                    "mt-2 flex items-center gap-1 text-xs",
                    cliStatus === "ok" ? "text-emerald-300" : "text-rose-300",
                  )}
                  role="status"
                  aria-live="polite"
                >
                  {cliStatus === "ok" ? (
                    <CheckCircle2 className="h-3.5 w-3.5" />
                  ) : (
                    <AlertCircle className="h-3.5 w-3.5" />
                  )}
                  {cliStatus === "ok" ? t(lang, "successCli") : t(lang, "failCli")}
                </div>
              )}
              <p className="mt-2 text-xs font-medium text-slate-400">{t(lang, "cliOutput")}</p>
              <pre
                className="mt-1 max-h-96 overflow-auto rounded bg-black/50 p-3 text-xs whitespace-pre-wrap text-slate-200"
                aria-live="polite"
              >
                {cliMut.isPending
                  ? t(lang, "cliRunning")
                  : cliOut || t(lang, "cliEmpty")}
              </pre>
              <p className="mt-2 text-[11px] text-slate-500">
                {t(lang, "cliShell")}:{" "}
                <code>
                  cd {q.data?.project_root || "…/Pred_sys_sKy_WC2026"} && source .venv/bin/activate
                  && python -m src.cli context
                </code>
              </p>
            </Card>
          </section>
        )}

        {tab === "grok" && (
          <section className="space-y-3">
            <Card>
              <div className="flex items-center gap-2 text-sm font-medium">
                <Bot className="h-4 w-4 text-violet-400" aria-hidden />
                {t(lang, "grokTitle")}
              </div>
              <p className="mt-1 text-xs text-slate-400">
                {t(lang, "grokHelp")} · level=<strong>{level}</strong> · lang=
                <strong>{lang}</strong>
              </p>
              <label className="sr-only" htmlFor="grok-q">
                {t(lang, "grokPlaceholder")}
              </label>
              <textarea
                id="grok-q"
                value={grokQ}
                onChange={(e) => setGrokQ(e.target.value)}
                rows={4}
                placeholder={t(lang, "grokPlaceholder")}
                className="mt-3 w-full rounded-md border border-white/10 bg-black/40 p-3 text-sm text-slate-100 outline-none focus:border-violet-400/50 focus-visible:ring-2 focus-visible:ring-violet-400"
              />
              <button
                type="button"
                disabled={grokMut.isPending || !grokQ.trim()}
                onClick={() => grokMut.mutate()}
                className="mt-2 inline-flex items-center gap-2 rounded-md bg-violet-600 px-3 py-2 text-sm font-medium text-white hover:bg-violet-500 focus:outline-none focus-visible:ring-2 focus-visible:ring-violet-300 disabled:opacity-50"
              >
                {grokMut.isPending ? (
                  <Loader2 className="h-4 w-4 animate-spin" />
                ) : (
                  <Activity className="h-4 w-4" />
                )}
                {t(lang, "grokRun")} ({level} · {lang.toUpperCase()})
              </button>
              <pre
                className="mt-3 max-h-[28rem] overflow-auto rounded bg-black/50 p-3 text-xs whitespace-pre-wrap text-slate-100"
                aria-live="polite"
              >
                {grokMut.isPending
                  ? t(lang, "grokThinking")
                  : grokOut || t(lang, "grokEmpty")}
              </pre>
              <p className="mt-2 text-[11px] text-slate-500">
                {t(lang, "grokShell")}:{" "}
                <code>
                  grok -p &quot;…&quot; --cwd {q.data?.project_root || "…"} --output-format plain
                  --max-turns 8 --yolo
                </code>
              </p>
            </Card>
          </section>
        )}
      </main>
    </div>
  );
}

function Card({
  children,
  className,
}: {
  children: React.ReactNode;
  className?: string;
}) {
  return (
    <div
      className={cn(
        "rounded-xl border border-white/10 bg-slate-900/60 p-4 shadow-lg shadow-black/20",
        className,
      )}
    >
      {children}
    </div>
  );
}

function ProbBar({ label, p, color }: { label: string; p: number; color: string }) {
  const pct = Math.round(100 * p);
  return (
    <div className="mt-3">
      <div className="flex justify-between text-sm">
        <span>{label}</span>
        <span className="font-mono text-slate-300" aria-label={`${label} ${pct}%`}>
          {pct}%
        </span>
      </div>
      <div
        className="mt-1 h-2 overflow-hidden rounded-full bg-white/10"
        role="progressbar"
        aria-valuenow={pct}
        aria-valuemin={0}
        aria-valuemax={100}
        aria-label={label}
      >
        <div className={cn("h-full rounded-full transition-all", color)} style={{ width: `${pct}%` }} />
      </div>
    </div>
  );
}
