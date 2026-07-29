import { NextRequest, NextResponse } from "next/server";
import { spawn } from "child_process";
import { projectRoot, venvPython } from "@/lib/paths";

export const dynamic = "force-dynamic";
export const maxDuration = 120;

const ALLOWED = new Set([
  "status",
  "snapshot",
  "predict",
  "report",
  "tokens",
  "stars",
  "context",
  "players",
  "run",
  "pdf",
]);

function runPythonCli(cmd: string, extraArgs: string[] = []): Promise<{ code: number; stdout: string; stderr: string }> {
  return new Promise((resolve) => {
    const py = venvPython();
    const root = projectRoot();
    const child = spawn(py, ["-m", "src.cli", cmd, ...extraArgs], {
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
    child.on("close", (code) => {
      resolve({ code: code ?? 1, stdout, stderr });
    });
  });
}

export async function POST(req: NextRequest) {
  try {
    const body = await req.json();
    const cmd = String(body.command || "").trim();
    if (!ALLOWED.has(cmd)) {
      return NextResponse.json(
        { error: `Command not allowed. Use one of: ${[...ALLOWED].join(", ")}` },
        { status: 400 },
      );
    }
    const extra: string[] = [];
    if (cmd === "pdf") {
      const lang = body.lang === "es" ? "es" : "en";
      extra.push("--lang", lang);
    }
    const result = await runPythonCli(cmd, extra);
    return NextResponse.json({
      command: `python -m src.cli ${cmd}${extra.length ? " " + extra.join(" ") : ""}`,
      cwd: projectRoot(),
      ...result,
    });
  } catch (e) {
    const msg = e instanceof Error ? e.message : String(e);
    return NextResponse.json({ error: msg }, { status: 500 });
  }
}

export async function GET() {
  return NextResponse.json({
    allowed: [...ALLOWED],
    python: venvPython(),
    cwd: projectRoot(),
    hint: 'POST { "command": "context" }',
  });
}
