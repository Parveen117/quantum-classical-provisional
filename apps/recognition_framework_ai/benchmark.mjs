/** Warm single-session benchmark for an already imported SDK. Run with Node.js. */
import { performance } from "node:perf_hooks";
import { readFileSync } from "node:fs";
import { cpus } from "node:os";
import { gzipSync } from "node:zlib";
import { createSession, version } from "../../spaces/recognition-framework-ai/recognition.mjs";

const session = createSession({ language: "en" });
const cases = [
  ["topic explanation", "morphic calculus", "source"],
  ["forward sandhi", "i + ū", "computed"],
  ["reverse search", "reverse yū", "computed"],
  ["Bell pair", "Bell minus", "computed"],
  ["finite curvature", "u=-3 v=5", "computed"],
  ["path", "path 1,2 vs 3", "computed"],
  ["loop", "loop 4,-1,2 | 3,0,5", "computed"],
  ["catalogue search", "sutra गुणः", "lookup"],
  ["unrelated question", "weekend flight tickets", "unsupported"],
];

function run(q, status) {
  session.clear();
  const start = performance.now();
  const result = session.ask(q);
  const ms = performance.now() - start;
  if (result.status !== status) throw Error(q + ": unexpected outcome " + result.status);
  return ms;
}

const rows = cases.map(([operation, question, expected]) => {
  for (let i = 0; i < 30; i++) run(question, expected);
  const times = Array.from({ length: 300 }, () => run(question, expected)).sort((a, b) => a - b);
  const percentile = (p) => Number(times[Math.ceil(times.length * p) - 1].toFixed(4));
  return { operation, samples: times.length, p50Ms: percentile(0.5), p95Ms: percentile(0.95) };
});
const bytes = readFileSync(new URL("../../spaces/recognition-framework-ai/recognition.mjs", import.meta.url));
console.log(
  JSON.stringify(
    {
      version,
      node: process.version,
      cpu: cpus()[0]?.model,
      sdkBytes: bytes.length,
      gzipBytes: gzipSync(bytes, { level: 9 }).length,
      rows,
    },
    null,
    2,
  ),
);
