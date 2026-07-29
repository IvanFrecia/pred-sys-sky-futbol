import { NextResponse } from "next/server";
import { loadDashboard } from "@/lib/loadReports";

export const dynamic = "force-dynamic";

/** Readiness: reports readable */
export async function GET() {
  try {
    const d = loadDashboard("en");
    const hasPred = !!(d.predictions as { predictions?: unknown } | null)?.predictions;
    return NextResponse.json({
      ok: hasPred,
      has_predictions: hasPred,
      has_context: !!d.context,
      project_root: d.project_root,
      ts_utc: d.ts_utc,
    });
  } catch (e) {
    return NextResponse.json(
      { ok: false, error: e instanceof Error ? e.message : String(e) },
      { status: 503 },
    );
  }
}
