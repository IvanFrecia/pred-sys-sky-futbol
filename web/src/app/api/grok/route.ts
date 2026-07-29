import { NextRequest, NextResponse } from "next/server";
import { spawn } from "child_process";
import { grokBin, projectRoot } from "@/lib/paths";
import { loadDashboard } from "@/lib/loadReports";
import type { Lang } from "@/lib/i18n";

export const dynamic = "force-dynamic";
export const maxDuration = 300;

function runGrok(prompt: string, cwd: string): Promise<{ code: number; stdout: string; stderr: string }> {
  return new Promise((resolve) => {
    const bin = grokBin();
    const args = [
      "-p",
      prompt,
      "--cwd",
      cwd,
      "--output-format",
      "plain",
      "--max-turns",
      "8",
      "--yolo",
    ];
    const child = spawn(bin, args, {
      cwd,
      env: { ...process.env },
    });
    let stdout = "";
    let stderr = "";
    child.stdout.on("data", (d) => {
      stdout += d.toString();
    });
    child.stderr.on("data", (d) => {
      stderr += d.toString();
    });
    child.on("error", (err) => {
      resolve({ code: 1, stdout, stderr: stderr + "\n" + err.message });
    });
    child.on("close", (code) => {
      resolve({ code: code ?? 1, stdout, stderr });
    });
  });
}

export async function POST(req: NextRequest) {
  try {
    const body = await req.json();
    const question = String(body.question || body.prompt || "").trim();
    const level = String(body.level || "fan");
    const lang: Lang = body.lang === "es" ? "es" : "en";
    if (!question) {
      return NextResponse.json(
        { error: lang === "es" ? "Falta la pregunta" : "question required" },
        { status: 400 },
      );
    }

    const dash = loadDashboard(lang);
    const pred = (dash.predictions as { predictions?: Record<string, number> } | null)?.predictions;
    const kid = dash.kid_summary_i18n[lang];

    const langRule =
      lang === "es"
        ? "Responde SIEMPRE en español claro. Si el nivel es kid/simple, oraciones cortas y sin jerga."
        : "Answer ALWAYS in clear English. If level is kid/simple, short sentences and no jargon.";

    const contextBlock = `
You are answering inside Pred_sys_sKy local host (WC2026 Final Spain vs Argentina).
${langRule}
Audience level: ${level}
  - kid: short sentences, analogies a child understands
  - fan: sports language, clear odds
  - analyst: edges, tokens, revenue $, pressure spectrum
  - scientist: Core_idea F⊥E, R equation, transparency that r are stylized priors

Live model snapshot:
- p(ESP lift)=${pred?.p_lift_a ?? "?"} p(ARG lift)=${pred?.p_lift_b ?? "?"}
- Summary favorite: ${kid.favorite} ${kid.favorite_pct}
- Project root: ${dash.project_root}
- Reports: LIVE_REPORT, TOKEN_FORECAST, STAR_SPECTRUM, FINAL_CONTEXT, CORE_IDEA.md

Prefer reading files under the project if you need exact numbers.
Keep answer structured.
`.trim();

    const fullPrompt = `${contextBlock}\n\nUser question:\n${question}`;
    const result = await runGrok(fullPrompt, projectRoot());

    return NextResponse.json({
      question,
      level,
      lang,
      grok_bin: grokBin(),
      command: `${grokBin()} -p "<prompt>" --cwd ${projectRoot()} --output-format plain --max-turns 8 --yolo`,
      ...result,
      answer: result.stdout || result.stderr,
    });
  } catch (e) {
    const msg = e instanceof Error ? e.message : String(e);
    return NextResponse.json({ error: msg }, { status: 500 });
  }
}

export async function GET() {
  return NextResponse.json({
    grok_bin: grokBin(),
    cwd: projectRoot(),
    hint: 'POST { "question": "…", "level": "kid", "lang": "es" }',
  });
}
