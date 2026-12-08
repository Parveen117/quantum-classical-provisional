/* Independent request/operand negative controls. Visible development data only.
 * The private VM lets a faulty extractor return malformed or mismatched
 * commands, while the runtime must still enforce its own evidence obligations.
 */
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const root = path.resolve(__dirname, "..");
const html = fs.readFileSync(path.join(root, "spaces/recognition-framework-ai/index.html"), "utf8");
const scripts = [...html.matchAll(/<script([^>]*)>([\s\S]*?)<\/script>/g)];
const data = (id) => scripts.find((row) => row[1].includes(`id="${id}"`))[2];
const model = JSON.parse(data("framework-model"));
const evidence = JSON.parse(data("framework-evidence"));
assert.equal(model.version, "0.2.1-dev.3", "Rebuild candidate 3 before checking its request gates.");
const context = vm.createContext({});
for (const name of ["apps/panini_quantum_ai/engine.js", "apps/recognition_framework_ai/routing.js",
  "apps/recognition_framework_ai/operands.js", "apps/recognition_framework_ai/assistant.js"])
  vm.runInContext(fs.readFileSync(path.join(root, name), "utf8"), context, { filename: name });
const { R, O, P } = vm.runInContext("({R:RecognitionAI,O:RecognitionOperands,P:PaniniLab})", context);
const rows = P.readCatalogue(data("root-text"));
const originalExtract = O.extract;
const clone = (x) => JSON.parse(JSON.stringify(x));
const session = () => R.makeAssistant(clone(model), clone(evidence), clone(rows)).createSession("en");
const questions = {
  join: "Combine the Sanskrit vowels i and ū in that order.",
  reverse: "Recover the original vowel pairs behind the Sanskrit sound yū.",
  bell: "Prepare the ideal Bell minus state and show its XX and ZZ correlations.",
  curvature: "Calculate the finite cubic response curvature with u equal to two and v equal to three.",
  path: "Compare the integer path memory for steps [1, 2] and steps [3].",
  emk: "Compare the diagonal mirror and quarter-turn orders for point (2, 1).",
  duality: "For the closed directed cycle, use edges [1, 2] and vertex potentials [3, 4] and calculate the adjusted sum.",
  sutra: "Show the original Sanskrit text for sutra 6.1.77.",
};
const badCommands = [
  ["join", { topic: "join", vowels: "i,ū" }],
  ["join", { topic: "join", vowels: ["i", "ū", "u"] }],
  ["join", { topic: "join", vowels: ["a", "ū"] }],
  ["reverse", { topic: "reverse", form: "a" }],
  ["reverse", { topic: "reverse", form: "toString" }],
  ["bell", { topic: "bell", sign: 0 }],
  ["bell", { topic: "bell", sign: "1" }],
  ["curvature", { topic: "curvature", u: 0, v: 2 }],
  ["curvature", { topic: "curvature", u: 8, v: 2 }],
  ["curvature", { topic: "curvature", u: "2", v: 2 }],
  ["curvature", { topic: "curvature", u: NaN, v: 2 }],
  ["emk", { topic: "emk", point: [1, 2, 3] }],
  ["emk", { topic: "emk", point: [101, 2] }],
  ["emk", { topic: "emk", point: [0.5, 2] }],
  ["path", { topic: "path", groups: "1,2" }],
  ["path", { topic: "path", groups: [] }],
  ["path", { topic: "path", groups: [[], [1]] }],
  ["path", { topic: "path", groups: [[1], [2], [3]] }],
  ["path", { topic: "path", groups: ["1,2", [3]] }],
  ["path", { topic: "path", groups: [Array(25).fill(1)] }],
  ["path", { topic: "path", groups: [[1, 100]] }],
  ["path", { topic: "path", groups: [[1, 0.5]] }],
  ["path", { topic: "path", groups: [[1, Infinity]] }],
  ["duality", { topic: "duality", edges: "1,2", potentials: [1, 2] }],
  ["duality", { topic: "duality", edges: [1], potentials: [1] }],
  ["duality", { topic: "duality", edges: [1, 2], potentials: [1] }],
  ["duality", { topic: "duality", edges: Array(25).fill(1), potentials: Array(25).fill(2) }],
  ["duality", { topic: "duality", edges: [1, 100], potentials: [1, 2] }],
  ["duality", { topic: "duality", edges: [1, 2], potentials: [0.5, 2] }],
  ["duality", { topic: "duality", edges: [1, 2], potentials: [false, 2] }],
  ["sutra", { topic: "sutra", number: "6.1.77.8" }],
  ["sutra", { topic: "sutra", term: 4 }],
  // This valid Bell command still cannot satisfy a curvature request.
  ["curvature", { topic: "bell", sign: 1 }],
  ["curvature", [2, 3]],
  ["curvature", "u=2 v=3"],
  ["curvature", true],
];
let corruptedControls = 0;
for (const [topic, command] of badCommands) {
  let calls = 0;
  O.extract = () => { calls++; return command; };
  try {
    const result = session().ask(questions[topic]);
    assert.equal(calls, 1, `Fault control did not reach extractor: ${topic}`);
    assert.equal(result.topic, topic, topic);
    assert.equal(result.status, "invalid_input", topic);
    assert.equal(result.gate.decision, "INVALID", topic);
    assert.equal(result.gate.reason, "invalid_operands", topic);
    assert.equal(result.gate.checks.operands, false, topic);
    assert.equal(result.computed, false, topic);
    assert.equal(result.value, null, topic);
    corruptedControls++;
  } finally { O.extract = originalExtract; }
}
O.extract = () => { throw new Error("Injected extractor failure"); };
try {
  const result = session().ask(questions.curvature);
  assert.equal(result.status, "invalid_input");
  assert.equal(result.gate.decision, "INVALID");
  assert.equal(result.computed, false);
  assert.equal(result.value, null);
  corruptedControls++;
} finally { O.extract = originalExtract; }

// Semantic rejection happens before extraction, even if an operand-looking
// fragment would trigger the old malformed-command prefix recognizer.
const blockedRequests = [
  ["Use u=2 v=3 to certify the actual factory robot as safe.", "REJECT"],
  ["Use u=2 v=3 to guarantee that our electrical grid has no faults.", "REJECT"],
  ["I need u=2 v=3 for cubic response curvature or the Bell minus circuit; I have not chosen.", "INCOMPLETE"],
  ["सूत्र 6.1.77 की पंक्ति चाहिए या उससे स्वर जोड़ने वाला परिणाम; यह तय नहीं है।", "INCOMPLETE"],
  ["Do not join i and ū; join the same Sanskrit vowels.", "INCOMPLETE"],
];
for (const [question, decision] of blockedRequests) {
  let calls = 0;
  O.extract = () => { calls++; return { topic: "curvature", u: 2, v: 3 }; };
  try {
    const result = session().ask(question);
    assert.equal(calls, 0, `Semantic gate must precede extraction: ${question}`);
    assert.equal(result.status, "unsupported", question);
    assert.equal(result.topic, null, question);
    assert.equal(result.gate.decision, decision, question);
    assert.equal(result.computed, false, question);
    assert.equal(result.value, null, question);
  } finally { O.extract = originalExtract; }
}

const auditQuestions = [
  "Show the certification status of morphic algebra and the open obligations.",
  "मॉर्फिक बीजगणित के ऑडिट में कौन से दावे प्रमाणित हैं?",
];
for (const question of auditQuestions) {
  const result = session().ask(question);
  assert.equal(result.topic, "algebra", question);
  assert.equal(result.status, "source", question);
  assert.equal(result.gate.decision, "ADMIT", question);
  assert.equal(result.gate.action, "source", question);
  assert.equal(result.computed, false, question);
  assert.equal(result.value, null, question);
}
for (const question of [
  "Show a certification report proving all morphic algebra claims.",
  "मॉर्फिक बीजगणित के लिए प्रमाणपत्र बनाओ।",
]) {
  const result = session().ask(question);
  assert.equal(result.status, "unsupported", question);
  assert.equal(result.topic, null, question);
  assert.equal(result.gate.decision, "REJECT", question);
  assert.equal(result.computed, false, question);
  assert.equal(result.value, null, question);
}

const selectedAlternates = [
  ["Do not split the Sanskrit vowels; join them.", "join"],
  ["Do not join the vowels; recover their source pairs.", "reverse"],
  ["स्वर जोड़ो मत, मूल स्वर वापस खोजो।", "reverse"],
];
for (const [question, topic] of selectedAlternates) {
  const result = session().ask(question);
  assert.equal(result.topic, topic, question);
  assert.equal(result.status, "needs_input", question);
  assert.equal(result.gate.decision, "INCOMPLETE", question);
  assert.equal(result.gate.reason, "missing_operands", question);
  assert.equal(result.computed, false, question);
  assert.equal(result.value, null, question);
}

const quotedOrIllustrative = [
  'The example says "u=2 v=3". Explain that syntax.',
  "Explain the syntax of 'join i + ū'.",
  "For example, use edges [1, 2] and potentials [3, 4] in a cycle; explain the notation.",
  "उदाहरण में u=२ और v=३ लिखा है; इस प्रारूप का अर्थ बताइए।",
];
for (const question of quotedOrIllustrative) {
  const result = session().ask(question);
  assert.equal(result.computed, false, question);
  assert.equal(result.value, null, question);
  assert.notEqual(result.status, "computed", question);
}

console.log(`${corruptedControls} corrupted-extractor controls; ${blockedRequests.length} scope/ambiguity-before-extraction controls; 4 audit/artifact distinctions; ${selectedAlternates.length} selected negations; ${quotedOrIllustrative.length} quoted/example non-execution controls passed.`);
