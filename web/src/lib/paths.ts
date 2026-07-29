import path from "path";
import fs from "fs";

/**
 * Pred_sys_sKy project root resolution:
 * 1) PRED_SKY_ROOT env
 * 2) /app/data (Cloud Run image layout)
 * 3) parent of web/ (local monorepo)
 */
export function projectRoot(): string {
  if (process.env.PRED_SKY_ROOT) {
    return path.resolve(process.env.PRED_SKY_ROOT);
  }
  const cloudData = "/app/data";
  if (fs.existsSync(path.join(cloudData, "reports"))) {
    return cloudData;
  }
  // next standalone may run from web/ or web/.next/standalone/web
  const candidates = [
    path.resolve(process.cwd(), ".."),
    path.resolve(process.cwd(), "../.."),
    path.resolve(__dirname, "../../.."),
    path.resolve(__dirname, "../../../.."),
  ];
  for (const c of candidates) {
    if (fs.existsSync(path.join(c, "reports")) || fs.existsSync(path.join(c, "src", "cli.py"))) {
      return c;
    }
  }
  return path.resolve(process.cwd(), process.env.PRED_SKY_ROOT || "..");
}

export function reportsDir(): string {
  return path.join(projectRoot(), "reports");
}

export function snapshotsDir(): string {
  return path.join(projectRoot(), "snapshots");
}

export function venvPython(): string {
  const root = projectRoot();
  const candidates = [
    path.join(root, ".venv", "bin", "python"),
    path.join(root, "venv", "bin", "python"),
    "/usr/bin/python3",
  ];
  for (const c of candidates) {
    if (fs.existsSync(c)) return c;
  }
  return "python3";
}

export function grokBin(): string {
  if (process.env.GROK_BIN) {
    return process.env.GROK_BIN;
  }
  const home = process.env.HOME || process.env.USERPROFILE || "";
  if (home) {
    return path.join(home, ".grok", "bin", "grok");
  }
  return "grok";
}
