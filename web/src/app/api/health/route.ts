import { NextResponse } from "next/server";

export const dynamic = "force-dynamic";

/** Unauthenticated liveness for Cloud Run / load balancers */
export async function GET() {
  return NextResponse.json({
    ok: true,
    service: "pred-sys-sky",
    ts_utc: new Date().toISOString(),
  });
}
