import { NextRequest, NextResponse } from "next/server";

/**
 * Optional HTTP Basic Auth for Cloud Run.
 * Secret Manager injects PRED_SKY_BASIC_AUTH_JSON as:
 *   {"email@domain":"password", ...}
 * Health checks skip auth.
 */
function parseUsers(): Record<string, string> {
  const raw = process.env.PRED_SKY_BASIC_AUTH_JSON || process.env.BASIC_AUTH_JSON || "";
  if (!raw.trim()) return {};
  try {
    const obj = JSON.parse(raw) as Record<string, string>;
    return obj && typeof obj === "object" ? obj : {};
  } catch {
    return {};
  }
}

export function middleware(req: NextRequest) {
  const path = req.nextUrl.pathname;
  if (path === "/api/health" || path === "/api/ready") {
    return NextResponse.next();
  }

  // Auth disabled only if explicitly set AND no secret users (local dev default)
  const users = parseUsers();
  const forceAuth = process.env.PRED_SKY_REQUIRE_AUTH === "1" || process.env.PRED_SKY_REQUIRE_AUTH === "true";
  if (Object.keys(users).length === 0 && !forceAuth) {
    return NextResponse.next();
  }
  if (Object.keys(users).length === 0 && forceAuth) {
    return new NextResponse("Auth misconfigured: no users in PRED_SKY_BASIC_AUTH_JSON", { status: 500 });
  }

  const header = req.headers.get("authorization") || "";
  if (!header.startsWith("Basic ")) {
    return unauthorized();
  }
  try {
    const decoded = atob(header.slice(6));
    const i = decoded.indexOf(":");
    const user = decoded.slice(0, i);
    const pass = decoded.slice(i + 1);
    if (users[user] != null && users[user] === pass) {
      const res = NextResponse.next();
      res.headers.set("X-Pred-Sky-User", user);
      return res;
    }
  } catch {
    /* fall through */
  }
  return unauthorized();
}

function unauthorized() {
  return new NextResponse("Authentication required", {
    status: 401,
    headers: {
      "WWW-Authenticate": 'Basic realm="Pred_sys_sKy", charset="UTF-8"',
      "Cache-Control": "no-store",
    },
  });
}

export const config = {
  matcher: ["/((?!_next/static|_next/image|favicon.ico).*)"],
};
