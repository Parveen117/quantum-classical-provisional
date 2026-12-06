const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const root = path.resolve(__dirname, "..");
const dir = path.join(root, "spaces/recognition-framework-ai");
const html = fs.readFileSync(path.join(dir, "index.html"), "utf8");
const scripts = [...html.matchAll(/<script([^>]*)>([\s\S]*?)<\/script>/g)];
const data = (id) => scripts.find((row) => row[1].includes('id="' + id + '"'))[2];
const model = JSON.parse(data("framework-model"));
const evidence = JSON.parse(data("framework-evidence"));
const theory = JSON.parse(data("theory-corpus"));
assert.equal(theory.sources, 18);
assert.deepEqual(theory, JSON.parse(fs.readFileSync(path.join(dir, "theory-corpus.json"))));
assert.deepEqual(model, JSON.parse(fs.readFileSync(path.join(dir, "model.json"))));
assert.deepEqual(evidence.evaluation, JSON.parse(fs.readFileSync(path.join(dir, "evaluation.json"))));
assert.deepEqual(
  evidence.conversation,
  JSON.parse(fs.readFileSync(path.join(dir, "conversation-evaluation.json"))),
);
assert.deepEqual(evidence.pilot, JSON.parse(fs.readFileSync(path.join(dir, "pilot-evaluation.json"))));
const runner = vm.createContext({});
for (const symbol of ["PaniniLab", "TheoryLibrary", "RecognitionAI"])
  vm.runInContext(scripts.find((row) => row[2].includes("const " + symbol + " ="))[2], runner);
const tools = vm.runInContext("({P:PaniniLab,R:RecognitionAI})", runner);
const app = tools.R.makeAssistant(model, evidence, tools.P.readCatalogue(data("root-text")), theory);
const publishedCases = [
  ...evidence.evaluation.cases,
  ...evidence.conversation.cases,
  ...evidence.pilot.cases,
];
for (const published of publishedCases) {
  const got = app.route(published.question);
  assert.equal(got.topic, published.topic, published.question);
  assert.ok(Math.abs(got.score - published.score) < 0.000002);
  assert.ok(Math.abs(got.margin - published.margin) < 0.000002);
}
const reply = (s, m = {}) => app.reply(s, m, "en");
for (const ref of evidence.operators.sandhi.join.reference) {
  const r = reply(ref.source_pair.join(" + "));
  assert.ok(r.computed);
  assert.equal(r.memory.surface, ref.surface);
  assert.equal(r.memory.rule, ref.rule);
  const back = reply("iska ulta?", r.memory);
  assert.ok(back.computed);
  assert.ok(back.text.includes(ref.source_pair.join(" + ")));
  const sutra = reply("which rule?", r.memory);
  assert.ok(sutra.text.startsWith(ref.rule));
}
assert.ok(!reply("iska ulta?").computed);
assert.ok(!reply("a + e").computed);
assert.ok(reply("sūtra 8.4.68").text.includes("अ अ"));
assert.ok(reply("sutra 9.9.9").text.includes("No matching"));
assert.ok(reply("sutra गुणः").text.includes("1.1.2"));
assert.equal(reply("a pancake recipe for breakfast").topic, null);
assert.equal(reply("morphic calculus ki derivative kya hai").method, "learned");
for (const [question, sourcePart] of [
  ["zero as cut kya hai in maths?", "SE27_CONNECTED_CUT_REFERENCE"],
  ["Zero as cut se physics theory kaise banti hai?", "uncut-cut-measurement/README.md"],
  ["Has quantum gravity been experimentally validated?", "native-quantum-gravity-consistency/README.md"],
  ["How does measurement cut derive spacetime?", "uncut-cut-measurement/MANUSCRIPT.md"],
  ["What remains open in RH positivity?", "MATHEMATICS_INDEX.md"],
  ["Does the framework prove Yang Mills mass gap?", "MATHEMATICS_INDEX.md"],
  ["What does the atom interferometer audit say?", "uncut-cut-measurement/README.md"],
]) {
  const result = reply(question);
  assert.equal(result.status, "source", question);
  assert.ok(result.source.includes(sourcePart), question);
  assert.ok(result.source.includes("/blob/"), question);
  assert.equal(result.computed, false);
}
assert.equal(reply("How do I cook breakfast?").status, "unsupported");
const cases = evidence.operators.curvature.reference;
assert.equal(Object.keys(cases).length, 196);
for (const [key, v] of Object.entries(cases)) {
  const [u, w] = key.split(",").map(Number);
  const result = reply("u=" + u + " v=" + w);
  assert.ok(result.computed);
  assert.ok(result.text.endsWith(v.curvature));
  assert.ok(Math.abs(tools.R.curvatureProbability(u, w, model.curvatureModel) - v.p) < 2e-10);
}
assert.ok(!reply("u=0 v=5").computed);
for (const sign of [1, -1]) {
  const result = tools.R.bellResult(evidence.operators.bell[String(sign)]);
  assert.ok(Math.abs(result.xx - sign) < 1e-12 && Math.abs(result.zz - 1) < 1e-12);
  assert.ok(reply(sign === 1 ? "bell plus" : "bell minus").computed);
}
assert.ok(reply("EMK point (2,1)").text.includes("(-2,1)"));
assert.ok(reply("EMK point (2,1)").text.includes("(2,-1)"));
assert.ok(!reply("EMK point (101,1)").computed);
assert.ok(reply("path 1,2 vs 3").text.includes("memory 2"));
assert.ok(reply("path 1,2 vs 3").text.includes("memory 0"));
for (let a = -3; a <= 3; a++)
  for (let b = -3; b <= 3; b++)
    for (let c = -3; c <= 3; c++) {
      const r = tools.R.pathMemory([a, b, c]);
      assert.equal(r.endpoint, a + b + c);
      assert.equal(r.memory, a * b + a * c + b * c);
    }
assert.ok(!reply("path 1,100000").computed);
console.log(
  "Browser routes, follow-up memory, published weights, both Bell signs, all 196 response queries and integer path checks passed.",
);

async function checkSdk() {
  const { pathToFileURL } = require("node:url");
  const sdk = await import(pathToFileURL(path.join(dir, "recognition.mjs")));
  assert.equal(sdk.version, model.version);
  const api = sdk.createSession({ language: "en" });
  const browser = app.createSession("en");
  for (const row of publishedCases) {
    api.clear();
    browser.clear();
    const r = api.ask(row.question);
    assert.deepEqual(r, JSON.parse(JSON.stringify(browser.ask(row.question))), row.question);
    if (row.expected === null) assert.equal(r.computed, false, row.question);
  }
  const ask = (q) => api.ask(q);
  for (const q of [
    "u=-3 v=5.25",
    "u=-3 v=5e2",
    "v=2 v=3",
    "u=2 v=3 v=4",
    "u=0 v=1",
    "u=7 v=8",
    "use u=1 v=2 for an unrelated payment",
    "EMK point (4,2) and (5,2)",
    "EMK point (0.5,2)",
    "EMK point (120,2)",
    "loop 2 | 1",
    "loop 1,2 | 3",
    "loop 2,3 | 101,-99",
    "loop 1,2 | 3,4 | 5,6",
    "path 1.2 vs 3",
    "path 100 vs 1",
    "a + e",
    "sutra 6.1.77.8",
  ]) {
    const r = ask(q);
    assert.equal(r.status, "invalid_input", q);
    assert.equal(r.value, null, q);
    assert.equal(r.computed, false, q);
  }
  for (const q of [null, 3, "", "  ", "x".repeat(361)]) assert.equal(ask(q).status, "invalid_input");
  assert.equal(ask("v=5, u=−3").value.exact, "-5/108");
  assert.equal(ask("u=−३ v=५").value.exact, "-5/108");
  assert.equal(ask("response curvature for two coefficients").status, "needs_input");
  assert.equal(ask("-3,5").value.exact, "-5/108");
  assert.equal(ask("Bell state phase change versus measurement").status, "needs_input");
  const independent = sdk.createSession({ language: "en" });
  assert.equal(independent.ask("minus").computed, false);
  assert.equal(ask("minus").value.xx, -1);
  assert.equal(ask("Bell plus and minus").computed, false);
  assert.equal(ask("morphic calculus").status, "source");
  assert.equal(ask("6.1.77").value.records[0].id, "6.1.77");
  assert.equal(ask("सूत्र ८.४.६८").status, "lookup");
  assert.equal(ask("9.9.9").status, "not_found");
  const join = ask("i + ū");
  join.memory.surface = "vi";
  assert.deepEqual(ask("iska ulta?").value.pairs, [
    ["i", "ū"],
    ["ī", "ū"],
  ]);
  assert.equal(ask("which rule?").value.records[0].id, "6.1.77");
  api.clear();
  assert.equal(ask("iska ulta?").status, "needs_input");
  ask("i + ū");
  ask("municipal parking application");
  assert.equal(ask("iska ulta?").status, "needs_input");
  assert.throws(() => sdk.createSession({ language: "xx" }), RangeError);
  assert.throws(() => api.ask("i + u", "xx"), RangeError);
  const loop = ask("loop 4,-1,2 | 3,0,5").value;
  assert.deepEqual(loop, {
    edges: [4, -1, 2],
    potentials: [3, 0, 5],
    adjusted: [1, 4, 0],
    before: 5,
    after: 5,
  });
  for (let length = 2; length <= 24; length++) {
    for (let phase = -4; phase <= 4; phase++) {
      const a = Array.from({ length }, (_, i) => (phase + 3 * i) % 13);
      const p = a.map((_, i) => (phase * i + 7) % 19);
      const r = ask("loop " + a.join(",") + " | " + p.join(",")).value;
      assert.equal(
        r.before,
        a.reduce((a, b) => a + b, 0),
      );
      assert.equal(r.after, r.before);
      for (let i = 0; i < length; i++) assert.equal(r.adjusted[i], a[i] + p[(i + 1) % length] - p[i]);
    }
  }
  console.log(
    "SDK and browser agree on all evaluation questions; operand validation, isolated sessions and 207 closed cycles passed.",
  );
}
checkSdk().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
