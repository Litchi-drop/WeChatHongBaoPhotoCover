// Offline browser regression test. Python generates reference data before the browser starts.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { pathToFileURL } = require("node:url");
const { execFileSync } = require("node:child_process");
const playwright = require("playwright-core");

function verdict(report) {
  return {
    passed: report.passed,
    ready: report.upload_ready,
    problems: report.hard.problems,
    issues: report.composition.issues.map((i) => [i.code, i.zone_id]),
    subject: Boolean(report.composition.subject),
  };
}

async function inspect(page, file) {
  const data = fs.readFileSync(file, "base64");
  return page.evaluate(async (s) => {
    const bytes = Uint8Array.from(atob(s), (c) => c.charCodeAt(0));
    return engine.check(new Blob([bytes]));
  }, data);
}

async function checkCompression(page) {
  const result = await page.evaluate(async () => {
    const { width, height, max_bytes } = engine.rules().canvas;
    const canvas = document.createElement("canvas");
    canvas.width = width;
    canvas.height = height;
    const ctx = canvas.getContext("2d");
    const pixels = ctx.createImageData(width, height);
    let seed = 42;
    for (let i = 0; i < pixels.data.length; i++) {
      seed = (Math.imul(1664525, seed) + 1013904223) >>> 0;
      pixels.data[i] = i % 4 === 3 ? 255 : seed >>> 24;
    }
    ctx.putImageData(pixels, 0, 0);
    const blob = await new Promise((resolve) => canvas.toBlob(resolve, "image/jpeg", 0.98));
    const exported = await engine.exportCover(blob);
    const report = await engine.check(exported);
    return { before: blob.size, after: exported.size, max_bytes, ready: report.upload_ready };
  });
  assert(result.before > result.max_bytes && result.after <= result.max_bytes && result.ready);
  console.log("JPEG compression", result);
}

async function test(folder) {
  const cases = JSON.parse(
    execFileSync(process.env.PYTHON || "python", ["tests/browser_cases.py", folder]),
  );
  const app = path.join(folder, "离线副本", "红包封面 Lab.html");
  fs.mkdirSync(path.dirname(app));
  fs.copyFileSync("index.html", app);
  const url = pathToFileURL(app).href;
  const runner = process.argv[2] || "chromium";
  const channel = ["chrome", "msedge"].includes(runner) ? runner : undefined;
  const browser = await (channel ? playwright.chromium : playwright[runner]).launch({ channel });
  try {
    const page = await browser.newPage({ offline: true, acceptDownloads: true });
    const errors = [];
    page.on("pageerror", (e) => errors.push(e.message));
    page.on("request", (r) => {
      if (r.url() !== url && !/^(data|blob):/.test(r.url())) errors.push(r.url().slice(0, 160));
    });
    await page.goto(url);
    await page.waitForSelector("#export:enabled");
    assert.match(await page.innerText("#version"), /离线便携版/);
    for (const [file, expected] of Object.entries(cases)) {
      const result = await inspect(page, file);
      assert.deepEqual(verdict(result), verdict(expected), path.basename(file));
      if (file.endsWith("borderline.png")) assert(Math.abs(result.composition.subject.y0 - 0.434) < 0.012);
    }
    console.log(runner, Object.keys(cases).length, "verdicts match Python");
    await page.setInputFiles("#file", "examples/good.png");
    await page.waitForFunction(() => document.getElementById("verdict").textContent === "需要转换规格");
    const [download] = await Promise.all([page.waitForEvent("download"), page.click("#export")]);
    const report = await inspect(page, await download.path());
    assert(report.upload_ready && report.passed);
    await checkCompression(page);
    assert.deepEqual(errors, []);
  } finally {
    await browser.close();
  }
}

const folder = fs.mkdtempSync(path.join(os.tmpdir(), "cover-test-"));
test(folder)
  .catch((e) => {
    console.error(e);
    process.exitCode = 1;
  })
  .finally(() => fs.rmSync(folder, { recursive: true, force: true }));
