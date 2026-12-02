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
assert.deepEqual(model, JSON.parse(fs.readFileSync(path.join(dir, "model.json"))));
assert.deepEqual(evidence.evaluation, JSON.parse(fs.readFileSync(path.join(dir, "evaluation.json"))));
assert.deepEqual(evidence.conversation, JSON.parse(fs.readFileSync(path.join(dir, "conversation-evaluation.json"))));
const runner = vm.createContext({});
for (const symbol of ["PaniniLab", "RecognitionAI"])
  vm.runInContext(scripts.find((row) => row[2].includes("const " + symbol + " ="))[2], runner);
const tools = vm.runInContext("({P:PaniniLab,R:RecognitionAI})", runner);
const app = tools.R.makeAssistant(model, evidence, tools.P.readCatalogue(data("root-text")));
for (const published of [...evidence.evaluation.cases, ...evidence.conversation.cases]) {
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
