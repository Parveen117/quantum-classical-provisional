/* Exposed development controls. These questions are not a held-out benchmark. */
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const cases = [
  ["Compute EMK at point (2,1) using the diagonal mirror and a ninety degrees counterclockwise turn.", "emk"],
  ["EMK mein point (2,1) ke liye diagonal mirror aur 90 degrees counterclockwise ghumav ka dono order batao.", "emk"],
  ["ईएमके में (2,1) पर विकर्ण दर्पण और 90 डिग्री वामावर्त घुमाव बताइए।", "emk"],
  ["Compute EMK for (90,37) with a quarter turn.", "emk"],
  ["Compute EMK for (2,1), rotate by 90 degrees counterclockwise.", "emk"],
  ["Compute EMK for (2,1) with a 90° counterclockwise turn.", "emk"],
  ["Compute EMK for (2,1) with a ninety degrees counter clockwise turn.", "emk"],
  ["Compute EMK for (2,1) with a ninety degrees anti clockwise turn.", "emk"],
  ["Compute EMK for (2,1) with a thirty degrees counterclockwise turn.", null, "unsupported_scope"],
  ["Compute EMK for (2,1) with a ninety degrees clockwise turn.", null, "unsupported_scope"],
  ["Compute EMK for (2,1) with a quarter turn clockwise.", null, "unsupported_scope"],
  ["Compute EMK for (2,1), rotate by 37.", null, "unsupported_scope"],
  ["Compute EMK for (2,1) with a 30° counterclockwise turn.", null, "unsupported_scope"],
  ["Compute EMK for (2,1) with a half turn.", null, "unsupported_scope"],
  ["Compute EMK for (2,1) with a quarter turn at an angle of 30 degrees.", null, "unsupported_scope"],
  ["Compute EMK for (2,1) with a ninety degrees turn.", null, "unsupported_scope"],
  ["ईएमके में (2,1) पर 90 डिग्री दक्षिणावर्त घुमाव की गणना कीजिए।", null, "unsupported_scope"],
  ["Explain the X and Z readings of the Bell circuit.", "bell"],
  ["Bell circuit ki XX aur ZZ readings ka matlab samjhao.", "bell"],
  ["बेल circuit के मापों और readings का संबंध समझाइए।", "bell"],
  ["Explain the edge readings and potential sum around a closed circuit.", "duality"],
  ["Calculate the ideal Bell state correlations along axes tilted by thirty degrees.", null, "unsupported_scope"],
  ["Compute Bell correlations for a noisy state.", null, "unsupported_scope"],
  ["In the morphic calculus notes, compute the finite cubic response curvature for u=2 and v=3.", "curvature"],
  ["In morphic recognition, calculate the integer path memory for paths [1,2] and [3].", "path"],
  ["Predict the finite cubic response curvature for u=2 and v=3 in the morphic calculus example.", "curvature"],
  ["Morphic calculus mein finite cubic response curvature u=2 aur v=3 ke liye calculate karo.", "curvature"],
  ["मॉर्फिक कलन में परिमित cubic response curvature u=2 v=3 की गणना कीजिए।", "curvature"],
  ["Explain how to calculate a rate in morphic calculus.", "calculus"],
  ["Explain how the morphic derivative rate is calculated from a declared clock.", "calculus"],
  ["Calculate the derivative in morphic calculus.", null, "unsupported_scope"],
  ["Use morphic calculus to predict the force between two magnets.", null, "unsupported_scope"],
  ["Explain morphic calculus and calculate finite cubic curvature for u=2 and v=3.", null, "ambiguous_intent"],
  ["In morphic calculus, explain the derivative and compute finite cubic curvature for u=2 and v=3.", null, "ambiguous_intent"],
  ["Explain morphic calculus and then calculate its derivative.", null, "unsupported_scope"],
];

if (require.main === module) {
  const root = path.resolve(__dirname, "..");
  const model = JSON.parse(fs.readFileSync(path.join(root, "spaces/recognition-framework-ai/model.json"))).router;
  model.intentPolicy = JSON.parse(fs.readFileSync(path.join(root, "apps/recognition_framework_ai/intent_policy.json")));
  const context = vm.createContext({});
  vm.runInContext(fs.readFileSync(path.join(root, "apps/recognition_framework_ai/routing.js"), "utf8"), context);
  const route = vm.runInContext("RecognitionRouting.makeRouter", context)(model);
  for (const [question, topic, reason] of cases) {
    const actual = route(question);
    assert.equal(actual.topic, topic, `${question}: ${JSON.stringify(actual)}`);
    if (reason) assert.equal(actual.reason, reason, question);
  }
  console.log(`Recognition AI v3 scope controls: ${cases.length}/${cases.length} passed`);
}

module.exports = cases;
