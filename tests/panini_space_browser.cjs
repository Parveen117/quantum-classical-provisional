/* Run the shipped browser engine against the exact native references. */
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const root = path.resolve(__dirname, "..");
const html = fs.readFileSync(path.join(root, "spaces/panini-quantum-ai/index.html"), "utf8");
const scripts = [...html.matchAll(/<script([^>]*)>([\s\S]*?)<\/script>/g)];
const native = JSON.parse(scripts.find((match) => match[1].includes('id="native-programs"'))[2]);
const corpus = scripts.find((match) => match[1].includes('id="sutra-data"'))[2];
const sandbox = { module: { exports: {} } };
vm.runInNewContext(scripts.find((match) => match[2].includes("const PaniniLab ="))[2], sandbox);
const lab = sandbox.module.exports;
const close = (actual, expected) =>
  assert.ok(Math.abs(actual - expected) < 1e-12, actual + " vs " + expected);

assert.deepEqual(
  JSON.parse(fs.readFileSync(path.join(root, "spaces/panini-quantum-ai/model.json"))),
  native.model.checkpoint,
);
assert.equal(native.model.training.pairs.length, 4);
assert.equal(Number(native.model.training.brierLoss), 0);
assert.equal(native.model.training.samePhasesAsBaseline, true);
const codes = new Set();
for (const [word, ref] of native.join.reference.entries()) {
  const [a, b] = ref.source_pair;
  const out = lab.forward(native, a, b);
  assert.ok(out.agrees);
  assert.equal(out.rule, ref.rule);
  assert.equal(out.surface, ref.surface);
  assert.equal(lab.forward(native, native.scripts[a], native.scripts[b]).surface, ref.surface);
  codes.add(out.code);
  // The reversible circuit must preserve its four inputs even with a nonzero output register.
  for (let target = 0; target < 8; target++) {
    const state = lab.run(7, native.join.gates, word | (target << 4));
    close(state[word | ((target ^ out.code) << 4)], 1);
  }
}
assert.equal(codes.size, 6);
for (const [name, reference] of Object.entries(native.searches)) {
  const out = lab.reverse(native, name);
  assert.ok(out.agrees);
  close(out.clean, 1);
  close(out.hitMass, lab.fraction(reference.matchingProbability));
  for (const [word, row] of out.candidates.entries()) {
    close(row.probability, lab.fraction(reference.probabilities[word]));
    assert.equal(row.match, native.join.reference[word].surface === name);
  }
}
const rows = lab.readCatalogue(corpus);
assert.equal(rows.length, 3983);
assert.equal(new Set(rows.map((row) => row.id)).size, 3983);
assert.equal(lab.findSutras(rows, "६.१.७७")[0].sanskrit, "इको यणचि");
assert.equal(lab.findSutras(rows, "6.1.101")[0].sanskrit, "अकः सवर्णे दीर्घः");
assert.equal(lab.findSutras(rows, "8.4.68")[0].line, 3984);
assert.equal(lab.findSutras(rows, "6.1").length, 223);
assert.ok(lab.findSutras(rows, "गुणः").some((row) => row.id === "1.1.2"));
assert.equal(lab.findSutras(rows, "9.9.999").length, 0);
assert.throws(() => lab.forward(native, "a", "i"));
assert.throws(() => lab.reverse(native, "unknown"));
console.log("16 joins, 128 reversible inputs, 96 search probabilities and 3,983 indexed records verified.");
