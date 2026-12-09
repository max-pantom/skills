#!/usr/bin/env node
// npx github:max-pantom/skills [options] [skills...]
// Same behavior as install.sh, but runs from the copy npx already downloaded (no extra network).
// Errors print as: [SKILLS INSTALL] Exx <message> -> <what to do>
"use strict";
const fs = require("fs"), path = require("path"), os = require("os");

const SRC = path.resolve(__dirname, "..");
const HELP = `Usage: npx github:max-pantom/skills [options] [skills...]

skills:   all (default) | numbers (02) | names (scene-decode)
options:
  --list          show available skills
  --dir <path>    project to install into (default: current folder)
  --claude        only .claude/skills/<name>/SKILL.md
  --plain         only skills/[NN]-name/
  --global        Claude Code skills into ~/.claude/skills (all projects)
  --force         overwrite existing installs
  -h, --help      this help`;

function err(code, msg, fix) { console.error(`[SKILLS INSTALL] ${code} ${msg} -> ${fix}`); process.exit(1); }

let dir = process.cwd(), mode = "both", global = false, force = false, list = false; const want = [];
const args = process.argv.slice(2);
for (let i = 0; i < args.length; i++) {
  const a = args[i];
  if (a === "--list") list = true;
  else if (a === "--dir") { if (!args[i + 1]) err("E01", "--dir needs a path", "pass --dir <project path>"); dir = path.resolve(args[++i]); }
  else if (a === "--claude") mode = "claude";
  else if (a === "--plain") mode = "plain";
  else if (a === "--global") { global = true; mode = "claude"; }
  else if (a === "--force") force = true;
  else if (a === "-h" || a === "--help") { console.log(HELP); process.exit(0); }
  else if (a.startsWith("-")) err("E01", `unknown option ${a}`, "run with --help");
  else want.push(a);
}
if (!fs.existsSync(dir)) err("E03", `project dir not found: ${dir}`, "create it or pass the right --dir");

const avail = fs.readdirSync(SRC).filter(b => /^\[\d+\]-/.test(b) && fs.existsSync(path.join(SRC, b, `${b}.md`))).sort();
if (!avail.length) err("E05", "no skills found in package", "reinstall: npx github:max-pantom/skills");
const desc = b => ((fs.readFileSync(path.join(SRC, b, `${b}.md`), "utf8").match(/^> (.*)$/m) || [, ""])[1]);
const num = b => b.slice(1, 3), nameOf = b => b.replace(/^\[\d+\]-/, "");

if (list) { for (const b of avail) console.log(b.padEnd(26) + " " + desc(b).slice(0, 90)); process.exit(0); }

let sel;
if (!want.length || want[0] === "all") sel = avail;
else sel = want.map(w => avail.find(b => w === num(b) || w === nameOf(b) || w === b) || err("E06", `unknown skill '${w}'`, "run with --list to see names and numbers"));

function copyCore(src, dst) { // .md/.txt + assets/ only; outputs folders are examples
  fs.mkdirSync(dst, { recursive: true });
  for (const f of fs.readdirSync(src)) {
    const p = path.join(src, f);
    if (/\.(md|txt)$/.test(f) && fs.statSync(p).isFile()) fs.copyFileSync(p, path.join(dst, f));
    if (f === "assets") fs.cpSync(p, path.join(dst, f), { recursive: true });
  }
}

const claudeRoot = global ? path.join(os.homedir(), ".claude", "skills") : path.join(dir, ".claude", "skills");
const done = [];
function place(dst, fn) {
  if (fs.existsSync(dst) && !force) { console.error(`[SKILLS INSTALL] E07 ${dst} exists -> skipped; re-run with --force to overwrite`); return; }
  fs.rmSync(dst, { recursive: true, force: true }); fn(); done.push(path.relative(dir, dst) || dst);
}
for (const b of sel) {
  const s = path.join(SRC, b);
  if (mode !== "claude") place(path.join(dir, "skills", b), () => copyCore(s, path.join(dir, "skills", b)));
  if (mode !== "plain") {
    const dst = path.join(claudeRoot, nameOf(b));
    place(dst, () => {
      copyCore(s, dst);
      const fm = `---\nname: ${nameOf(b)}\ndescription: ${JSON.stringify(desc(b))}\n---\n\n`;
      fs.writeFileSync(path.join(dst, "SKILL.md"), fm + fs.readFileSync(path.join(s, `${b}.md`), "utf8"));
    });
  }
}
if (!done.length) { console.log("[SKILLS INSTALL] nothing installed (all skipped)"); process.exit(0); }
console.log("Installed from github:max-pantom/skills:");
for (const d of done) console.log("  " + d);
if (sel.some(b => nameOf(b) === "scene-decode")) console.log("note: scene-decode's helper needs pillow + numpy (python3 -m pip install pillow numpy)");
