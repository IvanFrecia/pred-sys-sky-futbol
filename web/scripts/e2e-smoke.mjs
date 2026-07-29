#!/usr/bin/env node
/**
 * Lightweight e2e smoke for Pred_sys_sKy host (no browser automation).
 * Checks EN/ES dashboard, CLI allowlist, forbidden command, HTML basics.
 */
const BASE = process.env.HOST_URL || "http://127.0.0.1:3000";

async function j(path, opts) {
  const r = await fetch(`${BASE}${path}`, opts);
  const text = await r.text();
  let body;
  try {
    body = JSON.parse(text);
  } catch {
    body = text;
  }
  return { status: r.status, body };
}

function assert(cond, msg) {
  if (!cond) throw new Error(msg);
}

const results = [];

async function step(name, fn) {
  try {
    await fn();
    results.push({ name, ok: true });
    console.log(`✓ ${name}`);
  } catch (e) {
    results.push({ name, ok: false, err: e.message });
    console.error(`✗ ${name}: ${e.message}`);
  }
}

await step("HEALTH 200", async () => {
  const { status, body } = await j("/api/health");
  assert(status === 200, `status ${status}`);
  assert(body && body.ok === true, "health not ok");
});

await step("HOME 200", async () => {
  const r = await fetch(BASE);
  assert(r.status === 200, `status ${r.status}`);
  const html = await r.text();
  assert(html.includes("Pred_sys_sKy") || html.includes("pred") || html.includes("Host"), "missing brand");
  assert(html.includes("viewport"), "missing viewport");
});

await step("DASH EN", async () => {
  const { status, body } = await j("/api/dashboard?lang=en");
  assert(status === 200, `status ${status}`);
  assert(body.kid_summary_i18n?.en?.title?.includes("Spain"), "en title");
  assert(body.kid_summary_i18n?.es?.title?.includes("España"), "es title missing in i18n");
  assert(typeof body.predictions?.predictions?.p_lift_a === "number", "p_lift_a");
});

await step("DASH ES", async () => {
  const { status, body } = await j("/api/dashboard?lang=es");
  assert(status === 200, `status ${status}`);
  assert(body.kid_summary?.title?.includes("España"), `es kid title: ${body.kid_summary?.title}`);
  assert(body.kid_summary?.story?.length > 20, "es story");
});

await step("CLI allowlist", async () => {
  const { status, body } = await j("/api/cli");
  assert(status === 200, `status ${status}`);
  assert(body.allowed.includes("context"), "context allowed");
});

await step("CLI status", async () => {
  const { status, body } = await j("/api/cli", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ command: "status" }),
  });
  assert(status === 200, `status ${status}`);
  assert(body.code === 0, `exit ${body.code}`);
  assert((body.stdout || "").length > 10, "stdout empty");
});

await step("CLI forbid rm", async () => {
  const { status, body } = await j("/api/cli", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ command: "rm" }),
  });
  assert(status === 400, `expected 400 got ${status}`);
  assert(String(body.error || "").toLowerCase().includes("not allowed"), body.error);
});

await step("GROK endpoint meta", async () => {
  const { status, body } = await j("/api/grok");
  assert(status === 200, `status ${status}`);
  assert(body.hint, "hint");
});

const failed = results.filter((r) => !r.ok);
console.log("\n---");
console.log(`Passed ${results.length - failed.length}/${results.length}`);
if (failed.length) {
  process.exit(1);
}
