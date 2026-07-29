import { NextRequest, NextResponse } from "next/server";
import { spawn } from "child_process";
import fs from "fs";
import path from "path";
import { projectRoot, venvPython, reportsDir } from "@/lib/paths";

export const dynamic = "force-dynamic";
export const maxDuration = 120;

function runPdf(lang: string): Promise<{ code: number; stdout: string; stderr: string }> {
  return new Promise((resolve) => {
    const py = venvPython();
    const root = projectRoot();
    const child = spawn(py, ["-m", "src.cli", "pdf", "--lang", lang], {
      cwd: root,
      env: { ...process.env, PYTHONUNBUFFERED: "1" },
    });
    let stdout = "";
    let stderr = "";
    child.stdout.on("data", (d) => {
      stdout += d.toString();
    });
    child.stderr.on("data", (d) => {
      stderr += d.toString();
    });
    child.on("close", (code) => resolve({ code: code ?? 1, stdout, stderr }));
    child.on("error", (err) => resolve({ code: 1, stdout, stderr: String(err) }));
  });
}

export async function GET(req: NextRequest) {
  try {
    const lang = req.nextUrl.searchParams.get("lang") === "es" ? "es" : "en";
    const root = projectRoot();
    const py = venvPython();
    const hasCli = fs.existsSync(path.join(root, "src", "cli.py"));

    // Prefer generating fresh PDF when python CLI is available
    if (hasCli && fs.existsSync(py)) {
      const result = await runPdf(lang);
      if (result.code !== 0) {
        // fall through to cached file if any
        const cached = path.join(reportsDir(), `FULL_DATA_REPORT_latest_${lang}.pdf`);
        const cachedAny = path.join(reportsDir(), "FULL_DATA_REPORT_latest.pdf");
        const file = fs.existsSync(cached) ? cached : fs.existsSync(cachedAny) ? cachedAny : null;
        if (!file) {
          return NextResponse.json(
            { error: "PDF generation failed", stderr: result.stderr, stdout: result.stdout },
            { status: 500 },
          );
        }
      }
    }

    const preferred = path.join(reportsDir(), `FULL_DATA_REPORT_latest_${lang}.pdf`);
    const fallback = path.join(reportsDir(), "FULL_DATA_REPORT_latest.pdf");
    const file = fs.existsSync(preferred)
      ? preferred
      : fs.existsSync(fallback)
        ? fallback
        : null;

    if (!file) {
      return NextResponse.json(
        {
          error:
            "No PDF available. Run: python -m src.cli pdf --lang en  (or ensure PRED_SKY_ROOT points at project with reports/)",
        },
        { status: 404 },
      );
    }

    const buf = fs.readFileSync(file);
    const filename = `Pred_sys_sKy_full_report_${lang}_${new Date().toISOString().slice(0, 10)}.pdf`;
    return new NextResponse(buf, {
      status: 200,
      headers: {
        "Content-Type": "application/pdf",
        "Content-Disposition": `attachment; filename="${filename}"`,
        "Cache-Control": "no-store",
        "Content-Length": String(buf.length),
      },
    });
  } catch (e) {
    const msg = e instanceof Error ? e.message : String(e);
    return NextResponse.json({ error: msg }, { status: 500 });
  }
}
