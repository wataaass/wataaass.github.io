// ドリルの全問を、ページと同じブラウザの Python（Pyodide）で実行して答えを確かめる。
// 問題がすべて正しければ、実行結果を入れた drill/problems.json を書き出す。
// 使い方: python3 scripts/drill/problems.py && npm run drill:check
// 必要なもの: Playwright（npm install -g playwright などで入れておく）
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
import { startServer, siteRoot } from "../serve.mjs";

const require = createRequire(import.meta.url);
let chromium;
try {
  ({ chromium } = require("playwright"));
} catch {
  console.error("Playwright が見つかりません。npm install -g playwright で入れてから、NODE_PATH=$(npm root -g) をつけて実行してください。");
  process.exit(1);
}

const srcFile = path.join(siteRoot, "scripts/drill/problems.src.json");
const outFile = path.join(siteRoot, "drill/problems.json");
const problems = JSON.parse(fs.readFileSync(srcFile, "utf8"));

const server = await startServer(0);
const url = `http://localhost:${server.address().port}/drill/`;
const browser = await chromium.launch();
const page = await browser.newPage();
await page.goto(url);
await page.waitForFunction(() => typeof Py !== "undefined" && Py.status !== "wait", null, { timeout: 120000 });
if ((await page.evaluate(() => Py.status)) !== "ok") {
  console.error("Python を起動できませんでした");
  process.exit(1);
}

const norm = (s) => String(s || "").replace(/\r/g, "").split("\n").map((l) => l.replace(/\s+$/, "")).join("\n").replace(/\n+$/, "");
const run = (src) => page.evaluate(async (s) => {
  const r = await runPython(s);
  return { out: r.out, error: r.error, images: (r.images || []).map((i) => ({ w: i.w, h: i.h, first: Array.from(new Uint8Array(i.data).slice(0, 3)) })) };
}, src);
const text = (r) => norm(norm(r.out) + (r.error ? (norm(r.out) ? "\n" : "") + r.error : ""));

let ng = 0;
const ids = new Set();
for (const p of problems) {
  const fail = (msg) => { ng++; console.log(`NG ${p.id} ${p.title}: ${msg}`); };
  if (ids.has(p.id)) fail("id が重複");
  ids.add(p.id);
  const r = await run(p.code);
  p.output = text(r);
  if (p.kind === "predict") {
    const want = p.choices[p.answer];
    if (new Set(p.choices).size !== p.choices.length) fail("選択肢が重複");
    if (p.answerImage) {
      const got = r.images[0]?.first;
      if (!got || got.join() !== p.answerImage.join()) fail(`画像の色 ${got} が ${p.answerImage} と違う`);
    } else if (want.startsWith("エラーになる")) {
      const kind = /（(\w+)）/.exec(want)?.[1];
      if (!r.error) fail(`エラーにならない: ${JSON.stringify(p.output)}`);
      else if (kind && !r.error.startsWith(kind)) fail(`エラーの種類が違う: ${r.error}`);
    } else if (p.output !== want) {
      fail(`出力 ${JSON.stringify(p.output)} が正解 ${JSON.stringify(want)} と違う`);
    }
  } else if (p.kind === "bug") {
    const lines = p.code.split("\n").length;
    if (p.answer.some((n) => n < 1 || n > lines)) fail("行番号が範囲外");
    const f = await run(p.fixed);
    p.fixedOutput = text(f);
    if (f.error) fail(`直したコードでエラー: ${f.error}`);
    if (p.fixedOutput === p.output && JSON.stringify(f.images) === JSON.stringify(r.images)) fail("直しても結果が変わらない");
  } else if (p.kind === "edit") {
    const f = await run(p.fixed);
    if (text(f) !== norm(p.expected)) fail(`解答例の出力 ${JSON.stringify(text(f))} が expected と違う`);
    if (p.output === norm(p.expected)) fail("書き換え前から正解になっている");
  }
  if (!ng) process.stdout.write(".");
}
await browser.close();
server.close();
console.log(`\n${problems.length}問を確認しました。${ng ? `${ng}件の問題があります` : "すべて正しい"}`);
if (ng) process.exit(1);
fs.writeFileSync(outFile, JSON.stringify(problems, null, 1) + "\n");
console.log("drill/problems.json を書き出しました");
