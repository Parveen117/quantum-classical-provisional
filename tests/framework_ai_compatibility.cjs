/* Development compatibility checks against the byte-frozen 0.2.0 SDK.
 * These are visible regression cases, not an unseen language evaluation. */
const assert = require("node:assert/strict");
const path = require("node:path");
const { pathToFileURL } = require("node:url");
const root = path.resolve(__dirname, "..");

async function main() {
  const candidate = await import(pathToFileURL(path.join(root, "spaces/recognition-framework-ai/recognition.mjs")));
  const baseline = await import(pathToFileURL(path.join(root,
    "baselines/recognition-framework-ai/0.2.0/spaces/recognition-framework-ai/recognition.mjs")));
  assert.equal(baseline.version, "0.2.0");
  assert.equal(candidate.version, "0.2.1-dev.2");
  assert.deepEqual(Object.keys(candidate).sort(), Object.keys(baseline).sort());
  let comparisons = 0;

  function compare(oldSession, newSession, question, language) {
    const before = oldSession.ask(question, language), after = newSession.ask(question, language);
    for (const key of Object.keys(before)) {
      assert.ok(Object.hasOwn(after, key), `missing legacy field ${key}: ${question}`);
      assert.equal(typeof after[key], typeof before[key], `changed field type ${key}: ${question}`);
    }
    for (const key of ["topic", "status", "computed", "value", "memory", "source", "method", "evidence"])
      assert.deepEqual(after[key], before[key], `${key}: ${question}`);
    if (after.computed) {
      assert.equal(after.status, "computed", question);
      assert.notEqual(after.value, null, question);
    }
    comparisons++;
    return after;
  }

  const vowels = ["i", "ī", "u", "ū"];
  const valid = [
    ...vowels.flatMap((left) => vowels.map((right) => `${left} + ${right}`)),
    "इ + ऊ", "ई + उ", "u=-7 v=7", "u=7 v=-7", "u=1 v=1", "v=5, u=−3",
    "u=−३ v=५", "bell plus", "bell minus", "बेल माइनस", "EMK point (-100,100)",
    "EMK point (0,0)", "path -99,99 vs 0", `path ${Array(24).fill("99").join(",")}`,
    "loop -99,99 | 99,-99", "loop 4,-1,2 | 3,0,5", "sūtra 6.1.77",
    "सूत्र ८.४.६८", "sutra 9.9.9", "sutra गुणः",
  ];
  const invalid = [
    "a + e", "reverse a", "u=0 v=1", "u=8 v=1", "u=1 v=0.5", "u=1 v=3e2",
    "u=1 u=2", "u=999999999999999999999 v=1", "EMK point (-101,1)",
    "EMK point (1.5,2)", "EMK point (1,2", "path 100 vs 1", "path 1.1 vs 1",
    `path ${Array(25).fill("1").join(",")}`, "loop 1 | 2", "loop 1,2 | 3",
    "loop 1,2 | 3,100", "loop 1,2 | 3,4 | 5,6", "sutra 6.1.77.8",
    "use u=1 v=2 for an unrelated payment", null, 3, "", "  ", "x".repeat(361),
  ];
  for (const language of ["en", "hi"]) {
    const oldSession = baseline.createSession({ language });
    const newSession = candidate.createSession({ language });
    assert.deepEqual(Object.keys(newSession).sort(), Object.keys(oldSession).sort());
    for (const question of [...valid, ...invalid]) {
      oldSession.clear(); newSession.clear();
      compare(oldSession, newSession, question);
    }
    for (const trace of [
      ["i + ū", "iska ulta?", "which rule?"],
      ["response curvature for two coefficients", "-3,5"],
      ["Bell state phase change versus measurement", "minus"],
      ["morphic calculus", "i + ū", "municipal parking application", "iska ulta?"],
    ]) {
      oldSession.clear(); newSession.clear();
      for (const question of trace) compare(oldSession, newSession, question);
    }
    oldSession.clear(); newSession.clear();
    compare(oldSession, newSession, "iska ulta?");
    const oldReply = oldSession.ask("i + ū"), newReply = newSession.ask("i + ū");
    oldReply.memory.surface = "vi"; newReply.memory.surface = "vi";
    compare(oldSession, newSession, "iska ulta?");
    const independent = candidate.createSession({ language });
    assert.equal(independent.ask("which rule?").status, "needs_input");
    assert.equal(independent.ask("minus").computed, false);
    assert.throws(() => newSession.ask("i + u", "xx"), RangeError);
  }
  compare(baseline.createSession(), candidate.createSession(), "i + u");
  compare(baseline.createSession(), candidate.createSession(), "i + u", "en");
  assert.throws(() => candidate.createSession({ language: "xx" }), RangeError);
  assert.throws(() => candidate.createSession(null), TypeError);
  console.log(`${comparisons} legacy SDK comparisons passed, including exports, fields, exact values, Unicode operands, validation, sessions and clear().`);
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
