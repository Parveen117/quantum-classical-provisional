// Independent fault injection: a routed topic is never sufficient evidence to compute.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const crypto = require("node:crypto");
const root = path.resolve(__dirname, "..");
const source = path.join(root, "apps/recognition_framework_ai");
const html = fs.readFileSync(path.join(root, "spaces/recognition-framework-ai/index.html"), "utf8");
const scripts = [...html.matchAll(/<script([^>]*)>([\s\S]*?)<\/script>/g)];
const data = (id) => scripts.find((row) => row[1].includes('id="' + id + '"'))[2];
const originalModel = JSON.parse(data("framework-model"));
const originalEvidence = JSON.parse(data("framework-evidence"));
const contracts = JSON.parse(fs.readFileSync(path.join(source, "capabilities.json"), "utf8"));
for (const contract of Object.values(contracts.topics)) {
  const [repository, ...parts] = contract.ref.split(":");
  contract.source = originalModel.sourcePins[repository] + parts.join(":");
  delete contract.ref;
}
if (originalEvidence.contracts) assert.deepEqual(originalEvidence.contracts, contracts);
const context = vm.createContext({});
for (const file of ["apps/panini_quantum_ai/engine.js", "apps/recognition_framework_ai/routing.js", "apps/recognition_framework_ai/operands.js", "apps/recognition_framework_ai/assistant.js"])
  vm.runInContext(fs.readFileSync(path.join(root, file), "utf8"), context, { filename: file });
const { P, R } = vm.runInContext("({P: PaniniLab, R: RecognitionAI})", context);
const originalRows = P.readCatalogue(data("root-text"));
const clone = (value) => JSON.parse(JSON.stringify(value));
const digest = (value) => crypto.createHash("sha256").update(JSON.stringify(value), "utf8").digest("hex");
function bind({ evidence, rows }) {
  return {
    cards: Object.fromEntries(Object.entries(evidence.cards).map(([topic, card]) => [topic, digest(card)])),
    contracts: Object.fromEntries(Object.entries(evidence.contracts.topics).map(([topic, contract]) => [topic, digest(contract)])),
    witness: digest(rows.map(({ id, sanskrit, line }) => ({ id, sanskrit, line }))),
  };
}
if (originalModel.evidenceBindings) {
  assert.deepEqual(originalModel.evidenceBindings, bind({ evidence: originalEvidence, rows: originalRows }));
}
for (const [input, expected] of [
  ["", "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"],
  ["abc", "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"],
  ["abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq", "248d6a61d20638b8e5c026930c3e6039a33ce45964ff2167f6ecedd419db06c1"],
]) assert.equal(R.sha256(input), expected);
for (const text of ["स्वर इ ई उ ऊ", "Pāṇini 🔬", "x".repeat(1000), "\ud800", JSON.stringify({ en: "source", hi: "ध्वनि", bounds: ["ī", "ū"] })]) {
  assert.equal(R.sha256(text), crypto.createHash("sha256").update(text, "utf8").digest("hex"));
}

function make(change = () => {}) {
  const fixture = { model: clone(originalModel), evidence: clone(originalEvidence), rows: clone(originalRows) };
  fixture.evidence.contracts = clone(contracts);
  fixture.model.evidenceBindings = bind(fixture);
  change(fixture);
  return R.makeAssistant(fixture.model, fixture.evidence, fixture.rows).createSession("en");
}

let assertions = 0;
function blocked(question, decision, change, reason) {
  const session = make(change);
  const result = session.ask(question);
  assert.equal(result.status, "unsupported", question);
  assert.equal(result.computed, false, question);
  assert.equal(result.value, null, question);
  assert.equal(result.gate.decision, decision, question);
  if (reason) assert.equal(result.gate.reason, reason, question);
  assert.deepEqual(clone(result.memory), {}, question);
  assertions++;
}

blocked("i + ū", "INCOMPLETE", ({ evidence }) => { delete evidence.contracts; }, "missing_contract");
blocked("i + ū", "INVALID", ({ evidence }) => { evidence.contracts.schema = "unknown"; }, "malformed_contract");
blocked("i + ū", "INVALID", ({ evidence }) => {
  evidence.contracts.protocolSource = evidence.contracts.protocolSource.replace("7f185fadde6901097883baab507f7cbb273774ce", "0000000000000000000000000000000000000000");
}, "malformed_contract");
blocked("i + ū", "INCOMPLETE", ({ evidence }) => { delete evidence.contracts.topics.join; }, "missing_topic_contract");
blocked("i + ū", "INVALID", ({ evidence }) => { evidence.contracts.topics.join.kind = "source"; }, "malformed_topic_contract");
blocked("i + ū", "INCOMPLETE", ({ evidence }) => { delete evidence.cards.join; }, "missing_source_card");
blocked("i + ū", "INCOMPLETE", ({ evidence }) => { delete evidence.cards.join.source; }, "missing_source_source");
blocked("i + ū", "INVALID", ({ evidence }) => { evidence.cards.join.source = "https://example.com/claim"; }, "source_binding_mismatch");
blocked("i + ū", "INVALID", ({ evidence }) => {
  evidence.contracts.topics.join.source = evidence.cards.join.source.replace(/\/blob\/[0-9a-f]{40}\//, "/blob/master/");
  evidence.cards.join.source = evidence.contracts.topics.join.source;
}, "source_binding_mismatch");
blocked("i + ū", "INCOMPLETE", ({ evidence }) => { delete evidence.operators; }, "missing_operator_evidence");
blocked("i + ū", "INVALID", ({ evidence }) => { evidence.operators.sandhi.scripts["ū"] = "उ"; }, "malformed_sandhi_evidence");
blocked("i + ū", "INCOMPLETE", ({ rows }) => { rows.splice(0, rows.length); }, "missing_rule_record");
blocked("reverse yū", "INCOMPLETE", ({ evidence }) => { delete evidence.operators.sandhi.searches["yū"]; }, "missing_operator_evidence");
blocked("i + ū", "REJECT", ({ evidence }) => {
  evidence.operators.sandhi.join.reference[3].rule = "6.1.101";
}, "verification_failed");
// A corrupt forward certificate must also invalidate reverse, even when the
// search distribution itself still agrees. v0.2.0 ignored forward.agrees here.
blocked("reverse yū", "REJECT", ({ evidence }) => {
  evidence.operators.sandhi.join.reference[3].rule = "6.1.101";
}, "verification_failed");
blocked("i + ū", "REJECT", ({ evidence }) => {
  evidence.operators.sandhi.join.gates = [["unsupported-gate", 0]];
}, "verification_failed");
blocked("bell minus", "REJECT", ({ evidence }) => {
  evidence.operators.bell["-1"] = clone(evidence.operators.bell["1"]);
}, "verification_failed");
blocked("bell plus", "INCOMPLETE", ({ evidence }) => { delete evidence.operators.bell; }, "missing_operator_evidence");
blocked("u=-3 v=5", "INCOMPLETE", ({ evidence }) => { delete evidence.operators.curvature.reference["-3,5"]; }, "missing_reference_result");
blocked("u=-3 v=5", "REJECT", ({ evidence }) => { evidence.operators.curvature.reference["-3,5"].curvature = "5/108"; }, "verification_failed");
blocked("u=-3 v=5", "REJECT", ({ evidence }) => { evidence.operators.curvature.reference["-3,5"].p = 2; }, "verification_failed");
blocked("sutra 6.1.77", "INCOMPLETE", (fixture) => { fixture.rows = []; }, "missing_witness");
blocked("sutra 6.1.77", "INVALID", ({ rows }) => { rows[0].line = -1; }, "malformed_witness");
blocked("morphic calculus", "INVALID", ({ evidence }) => { evidence.cards.calculus.source += "-unreviewed"; }, "source_binding_mismatch");
blocked("morphic calculus", "INVALID", ({ evidence }) => { evidence.cards.calculus.en = "Every manuscript claim is proved."; }, "cards_digest_mismatch");
blocked("morphic calculus", "INVALID", ({ evidence }) => { evidence.cards.calculus.hi = "Sabhi daave bina shart pramanit hain."; }, "cards_digest_mismatch");
blocked("i + ū", "INVALID", ({ evidence }) => { evidence.contracts.topics.join.bounds.vowels.push("a"); }, "contracts_digest_mismatch");
blocked("sutra 6.1.77", "INVALID", ({ rows }) => { rows.find((r) => r.id === "6.1.77").sanskrit = "परिवर्तित पाठ"; }, "witness_digest_mismatch");
blocked("i + ū", "INVALID", ({ rows }) => { rows.find((r) => r.id === "6.1.77").sanskrit = "परिवर्तित पाठ"; }, "witness_digest_mismatch");
blocked("morphic calculus", "INCOMPLETE", ({ model }) => { delete model.evidenceBindings.cards.calculus; }, "missing_cards_digest");
blocked("i + ū", "INCOMPLETE", ({ model }) => { delete model.evidenceBindings.witness; }, "missing_witness_digest");
blocked("i + ū", "INCOMPLETE", ({ model }) => { delete model.evidenceBindings.contracts.join; }, "missing_contracts_digest");
blocked("i + ū", "INVALID", ({ model }) => { model.evidenceBindings.cards.join = "not-a-digest"; }, "malformed_evidence_digest");
const unrelatedMissing = make(({ model }) => { delete model.evidenceBindings.cards.calculus; });
assert.equal(unrelatedMissing.ask("bell minus").status, "computed");

const session = make();
for (const question of ["i + ū", "reverse yū", "bell minus", "u=-3 v=5", "path 1,2 vs 3", "EMK point (2,1)", "loop 4,-1,2 | 3,0,5"]) {
  const result = session.ask(question);
  assert.equal(result.status, "computed", question);
  assert.equal(result.gate.decision, "ADMIT", question);
  assert.ok(Object.values(result.gate.checks).every((value) => value === true), question);
  assert.equal(typeof result.evidence, "string", question);
  assertions++;
}
for (const question of ["a + e", "u=0 v=2", "EMK point (101,0)", "loop 1 | 2", "use u=1 v=2 for an unrelated payment"]) {
  const result = session.ask(question);
  assert.equal(result.status, "invalid_input", question);
  assert.equal(result.gate.decision, "INVALID", question);
  assert.equal(result.computed, false, question);
  assert.equal(result.value, null, question);
  assertions++;
}
const pending = session.ask("join two vowels using sandhi");
assert.equal(pending.status, "needs_input");
assert.equal(pending.gate.decision, "INCOMPLETE");
assert.equal(session.ask("ई + ऊ").value.surface, "yū");
assert.deepEqual(clone(session.ask("इसका उल्टा?").value.pairs), [["i", "ū"], ["ī", "ū"]]);
assert.equal(session.ask("कौन सा सूत्र?").value.records[0].id, "6.1.77");
assert.equal(session.ask("विच्छेद यू").value.surface, "yū");
assert.equal(session.ask("बेल अवस्था माइनस").value.xx, -1);
assert.equal(session.ask("sutra 9.9.9").gate.decision, "INCOMPLETE");
assert.equal(session.ask("sutra 6.1.77").gate.decision, "ADMIT");
const explanation = session.ask("morphic calculus");
assert.equal(explanation.status, "source");
assert.equal(explanation.gate.action, "source");
assert.equal(explanation.computed, false);
session.clear();
assert.equal(session.ask("इसका उल्टा?").gate.decision, "INCOMPLETE");
console.log(`RNKE application gate: ${assertions} operator/source/input and corruption cases passed; Devanagari followups, complete inverse sets, and existing statuses passed.`);
