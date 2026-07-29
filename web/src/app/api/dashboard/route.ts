import { NextRequest, NextResponse } from "next/server";
import { loadDashboard } from "@/lib/loadReports";
import type { Lang } from "@/lib/i18n";

export const dynamic = "force-dynamic";

export async function GET(req: NextRequest) {
  try {
    const langParam = req.nextUrl.searchParams.get("lang");
    const lang: Lang = langParam === "es" ? "es" : "en";
    const data = loadDashboard(lang);
    return NextResponse.json(data);
  } catch (e) {
    const msg = e instanceof Error ? e.message : String(e);
    return NextResponse.json({ error: msg }, { status: 500 });
  }
}
