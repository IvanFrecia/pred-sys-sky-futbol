import fs from "fs";
import path from "path";
import { reportsDir, snapshotsDir, projectRoot } from "./paths";
import { kidCopy, type Lang } from "./i18n";

function readJsonSafe(filePath: string): unknown | null {
  try {
    if (!fs.existsSync(filePath)) return null;
    return JSON.parse(fs.readFileSync(filePath, "utf-8"));
  } catch {
    return null;
  }
}

function readTextSafe(filePath: string): string | null {
  try {
    if (!fs.existsSync(filePath)) return null;
    return fs.readFileSync(filePath, "utf-8");
  } catch {
    return null;
  }
}

export type DashboardPayload = {
  ts_utc: string;
  project_root: string;
  snapshot: unknown;
  predictions: unknown;
  tokens: unknown;
  stars: unknown;
  context: unknown;
  status: unknown;
  markdown: {
    live_report: string | null;
    core_idea: string | null;
    final_context: string | null;
    token_forecast: string | null;
    star_spectrum: string | null;
  };
  kid_summary: ReturnType<typeof kidCopy>;
  kid_summary_i18n: { en: ReturnType<typeof kidCopy>; es: ReturnType<typeof kidCopy> };
};

export function loadDashboard(lang: Lang = "en"): DashboardPayload {
  const rd = reportsDir();
  const sd = snapshotsDir();
  const root = projectRoot();

  const predictions = readJsonSafe(path.join(rd, "predictions_latest.json")) as Record<
    string,
    unknown
  > | null;
  const tokens = readJsonSafe(path.join(rd, "TOKEN_FORECAST_latest.json"));
  const stars = readJsonSafe(path.join(rd, "STAR_SPECTRUM_latest.json"));
  const context = readJsonSafe(path.join(rd, "FINAL_CONTEXT_latest.json")) as Record<
    string,
    unknown
  > | null;
  const status = readJsonSafe(path.join(root, "logs", "status.json"));
  const snapshot = readJsonSafe(path.join(sd, "latest.json"));

  const pred = (predictions?.predictions || {}) as Record<string, number>;
  const pEsp = typeof pred.p_lift_a === "number" ? pred.p_lift_a : 0.55;
  const pArg = typeof pred.p_lift_b === "number" ? pred.p_lift_b : 0.45;
  const espFav = pEsp >= pArg;
  const favPct = `${(100 * Math.max(pEsp, pArg)).toFixed(0)}%`;
  const dogPct = `${(100 * Math.min(pEsp, pArg)).toFixed(0)}%`;

  const ctxPair = (
    context as {
      key_pairs?: {
        messi_vs_yamal_context?: Record<string, { R?: number; F?: number; M?: number }>;
      };
    }
  )?.key_pairs?.messi_vs_yamal_context;

  const messiR = ctxPair?.Messi?.R != null ? Math.round(100 * ctxPair.Messi.R) : undefined;
  const yamalR = ctxPair?.Yamal?.R != null ? Math.round(100 * ctxPair.Yamal.R) : undefined;
  const opts = { espFav, favPct, dogPct, messiR, yamalR };

  const kid_summary_i18n = {
    en: kidCopy("en", opts),
    es: kidCopy("es", opts),
  };

  return {
    ts_utc: new Date().toISOString(),
    project_root: root,
    snapshot,
    predictions,
    tokens,
    stars,
    context,
    status,
    markdown: {
      live_report: readTextSafe(path.join(rd, "LIVE_REPORT_latest.md")),
      core_idea: readTextSafe(path.join(root, "CORE_IDEA.md")),
      final_context: readTextSafe(path.join(rd, "FINAL_CONTEXT_latest.md")),
      token_forecast: readTextSafe(path.join(rd, "TOKEN_FORECAST_latest.md")),
      star_spectrum: readTextSafe(path.join(rd, "STAR_SPECTRUM_latest.md")),
    },
    kid_summary: kid_summary_i18n[lang],
    kid_summary_i18n,
  };
}
