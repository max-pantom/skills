#!/usr/bin/env node
// [03] match-loop: deterministic screenshot of a web build (Three.js, Babylon, PlayCanvas, plain canvas).
//   node capture-web.js <url> <out.png> <width> <height> [--wait-for "window.DONE"] [--timeout 30000]
// Needs: npm i playwright && npx playwright install chromium
// Your page should set window.DONE = true after the frame you want is rendered (freeze time/animation first).
const [url, out, w, h, ...rest] = process.argv.slice(2);
const opt = (k, d) => { const i = rest.indexOf(k); return i >= 0 ? rest[i + 1] : d; };
const err = (c, m, f) => { console.error(`[SKILL 03 match-loop] ${c} ${m} -> ${f}`); process.exit(1); };
if (!url || !out || !w || !h) err("E04", "usage: capture-web.js <url> <out.png> <width> <height>", "pass all four arguments");
let chromium; try { ({ chromium } = require(require.resolve("playwright", { paths: [process.cwd(), __dirname] }))); } catch { err("E04", "playwright not installed", "npm i playwright && npx playwright install chromium"); }
(async () => {
  const b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader"] }).catch(e => err("E04", "cannot launch chromium (" + e.message.split("\n")[0] + ")", "npx playwright install chromium"));
  const p = await b.newPage({ viewport: { width: +w, height: +h } });
  const errors = []; p.on("pageerror", e => errors.push(e.message));
  await p.goto(url).catch(e => err("E04", "cannot open " + url, "start the dev server / check the URL"));
  const wf = opt("--wait-for", "window.DONE");
  await p.waitForFunction(wf, null, { timeout: +opt("--timeout", 30000) }).catch(() => console.error(`[SKILL 03 match-loop] E04 ${wf} never became true -> set it after the frame renders, or pass --wait-for "true" with --timeout`));
  if (errors.length) console.error("page errors:\n  " + errors.join("\n  "));
  await p.screenshot({ path: out }); await b.close(); console.log("captured", out, `${w}x${h}`);
})();
