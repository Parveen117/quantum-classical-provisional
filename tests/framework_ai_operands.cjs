/* Visible development contracts for the controlled operand grammar.
 * No sealed dataset is read here. Use --sdk after the build includes the module.
 */
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const { pathToFileURL } = require("node:url");
const root = path.resolve(__dirname, "..");
const context = vm.createContext({});
vm.runInContext(fs.readFileSync(path.join(root, "apps/recognition_framework_ai/operands.js"), "utf8"), context);
const extract = vm.runInContext("RecognitionOperands.extract", context);
const plain = (value) => JSON.parse(JSON.stringify(value));
const bad = (topic) => ({ topic, invalid: true });

const positives = [
  ["join", "Please combine the Sanskrit vowels i and ū in that order.", { topic: "join", vowels: ["i", "ū"] }],
  ["join", "Sanskrit mein ī ke baad u jodo.", { topic: "join", vowels: ["ī", "u"] }],
  ["join", "इ को ऊ से मिलाइए और संधि का परिणाम बताइए।", { topic: "join", vowels: ["i", "ū"] }],
  ["join", "पहले ई और फिर उ जोड़कर ध्वनि बताइए।", { topic: "join", vowels: ["ī", "u"] }],
  ["join", "Join 'short i' with 'long u' using Sanskrit sandhi.", { topic: "join", vowels: ["i", "ū"] }],
  ["join", "I want to combine u with ī.", { topic: "join", vowels: ["u", "ī"] }],
  ["join", "Put ū after i and give the sandhi sound.", { topic: "join", vowels: ["i", "ū"] }],
  ["reverse", "List every original vowel pair for the Sanskrit sound yū.", { topic: "reverse", form: "yū" }],
  ["reverse", "Sanskrit ki vī dhwani ke saare mool jode batao.", { topic: "reverse", form: "vī" }],
  ["reverse", "यू ध्वनि के सभी मूल स्वर-जोड़े निकालिए।", { topic: "reverse", form: "yū" }],
  ["reverse", "I need the possible parents of a sound, ī.", { topic: "reverse", form: "ī" }],
  ["bell", "Prepare the ideal Bell minus state and show its XX and ZZ correlations.", { topic: "bell", sign: -1 }],
  ["bell", "Bell plus ki circuit dikhao.", { topic: "bell", sign: 1 }],
  ["bell", "बेल माइनस अवस्था तैयार करके सहसंबंध दिखाइए।", { topic: "bell", sign: -1 }],
  ["curvature", "Calculate the finite cubic curvature when u is minus two and v equals five.", { topic: "curvature", u: -2, v: 5 }],
  ["curvature", "Cubic response mein u ko minus do aur v ko paanch lo; curvature batao.", { topic: "curvature", u: -2, v: 5 }],
  ["curvature", "u का मान ऋण एक है और v का छह। वक्रता निकालिए।", { topic: "curvature", u: -1, v: 6 }],
  ["curvature", "वक्रता निकालो: u = -३ और v = ५।", { topic: "curvature", u: -3, v: 5 }],
  ["curvature", "For the cubic response, u and v are both negative two; calculate the curvature.", { topic: "curvature", u: -2, v: -2 }],
  ["curvature", "Wahi seemit cubic misaal lo: u aur v dono integer minus do hain. Is jodi ka curvature dekhna hai.", { topic: "curvature", u: -2, v: -2 }],
  ["curvature", "For the finite model let u equal to three and v equal to four, then calculate curvature.", { topic: "curvature", u: 3, v: 4 }],
  ["emk", "For point (2, -3), compare the diagonal mirror and quarter-turn in both orders.", { topic: "emk", point: [2, -3] }],
  ["emk", "EMK mein bindu (दो, ऋण तीन) par dono kramon ki tulna karo.", { topic: "emk", point: [2, -3] }],
  ["emk", "बिंदु (२, -३) पर दर्पण और चौथाई घुमाव के दोनों क्रम निकालिए।", { topic: "emk", point: [2, -3] }],
  ["emk", "Compare EMK compositions for x equal to minus one hundred and y equal to one hundred.", { topic: "emk", point: [-100, 100] }],
  ["path", "Compare integer path memory for steps [1, 2] and steps [3].", { topic: "path", groups: [[1, 2], [3]] }],
  ["path", "Kadam [one, minus two, three] aur kadam [two] ki path memory batao.", { topic: "path", groups: [[1, -2, 3], [2]] }],
  ["path", "पहले रास्ते के कदम [१, २] और दूसरे के [३] हैं; स्मृति की तुलना करें।", { topic: "path", groups: [[1, 2], [3]] }],
  ["path", "Compare path memory for steps one, two with steps three.", { topic: "path", groups: [[1, 2], [3]] }],
  ["path", "Calculate path memory for steps [ninety-nine, minus ninety-nine].", { topic: "path", groups: [[99, -99]] }],
  ["duality", "For a closed directed cycle, edges [4, -1, 2] and vertex potentials [3, 0, 5]: calculate the adjusted edges and sum.", { topic: "duality", edges: [4, -1, 2], potentials: [3, 0, 5] }],
  ["duality", "Band cycle mein potentials [3, 0, 5] aur edges [4, -1, 2] hain; naya yog batao.", { topic: "duality", potentials: [3, 0, 5], edges: [4, -1, 2] }],
  ["duality", "बंद चक्र में किनारों के भार [चार, ऋण एक, दो] और विभव [तीन, शून्य, पाँच] हैं; नया योग निकालिए।", { topic: "duality", edges: [4, -1, 2], potentials: [3, 0, 5] }],
  ["duality", "The cycle edges are 4, -1, 2 and vertex potentials are 3, 0, 5; compute their adjusted sum.", { topic: "duality", edges: [4, -1, 2], potentials: [3, 0, 5] }],
  ["sutra", "सूत्र 6.1.77 के लिए संग्रह में सुरक्षित संस्कृत पंक्ति चाहिए।", { topic: "sutra", number: "6.1.77" }],
  ["sutra", "Show the pinned Sanskrit line for rule ६.१.१०१.", { topic: "sutra", number: "6.1.101" }],
];

// Additional role spelling checks are kept separate so SDK examples retain
// stable indexes into the primary cases above.
positives.push(
  ["reverse", "I'd like a complete list of original vowel pairs behind yū.", { topic: "reverse", form: "yū" }],
  ["curvature", "वक्रता निकालिए: यू का मान ऋण तीन और वी का मान पाँच है।", { topic: "curvature", u: -3, v: 5 }],
  ["emk", "एक्स का मान दो और वाई का ऋण तीन लेकर EMK के दोनों क्रम निकालिए।", { topic: "emk", point: [2, -3] }],
  ["curvature", "यू और वी दोनों दो हैं; सीमित घन प्रतिक्रिया की वक्रता निकालिए।", { topic: "curvature", u: 2, v: 2 }],
  ["path", "Take steps one, two, then calculate their integer path memory.", { topic: "path", groups: [[1, 2]] }],
  ["duality", "For the directed cycle take edges one, two and potentials zero, zero; show the adjusted sum.", { topic: "duality", edges: [1, 2], potentials: [0, 0] }],
);

const negatives = [
  ["join", "Join a and u using Sanskrit sandhi.", bad("join")],
  ["join", "Join i and u and ū.", bad("join")],
  ["join", "Do not combine i and ū.", null],
  ["join", "The example says 'join i and ū'; explain the syntax.", null],
  ["join", "Maybe join i and u or i and ū.", null],
  ["reverse", "Recover the parents of e.", bad("reverse")],
  ["reverse", "Recover the parents of ī and ū.", bad("reverse")],
  ["reverse", "यू का विच्छेद मत कीजिए।", null],
  ["bell", "Explain the difference between Bell plus and Bell minus.", null],
  ["bell", "Do not prepare Bell minus.", null],
  ["bell", "What is a Bell state?", null],
  ["bell", "Why does the ideal Bell minus state have those XX correlations?", null],
  ["bell", "बेल माइनस अवस्था का सहसंबंध ऐसा क्यों है?", null],
  ["curvature", "Use the cubic curvature rule with u equal to one half and v equal to four.", bad("curvature")],
  ["curvature", "Curvature wale cubic model mein u ko nau aur v ko do lo; usi formula se result chahiye.", bad("curvature")],
  ["curvature", "उसी घन प्रतिक्रिया में u शून्य और v पाँच है; वक्रता की गणना कर दीजिए।", bad("curvature")],
  ["curvature", "Calculate curvature with u=2.5 and v=3.", bad("curvature")],
  ["curvature", "Calculate curvature with u=2/3 and v=3.", bad("curvature")],
  ["curvature", "Calculate curvature with u=two thirds and v=3.", bad("curvature")],
  ["curvature", "Calculate curvature with u=3e2 and v=3.", bad("curvature")],
  ["curvature", "Calculate curvature with u=2kg and v=3.", bad("curvature")],
  ["curvature", "Calculate curvature with u=two two and v=3.", bad("curvature")],
  ["curvature", "Calculate curvature with u=minus -2 and v=3.", bad("curvature")],
  ["curvature", "Calculate curvature with u=2 to four and v=3.", bad("curvature")],
  ["curvature", "Calculate curvature with u=2 and u=3 and v=4.", bad("curvature")],
  ["curvature", "Calculate curvature with u=2.", bad("curvature")],
  ["curvature", "Explain the notation u=2 and v=3.", null],
  ["curvature", "The quoted assignments 'u=2' and 'v=3' occur in a document.", null],
  ["curvature", "Use u two or three and v four.", null],
  ["emk", "Compare the EMK maps for point (101, 0).", bad("emk")],
  ["emk", "Compare the EMK maps for point (1/2, 0).", bad("emk")],
  ["emk", "Compare the EMK maps for point (2, 3, 4).", bad("emk")],
  ["emk", "Compare the EMK maps for point (2, 3].", bad("emk")],
  ["emk", "Compare the EMK maps for x two and y one hundred and one.", bad("emk")],
  ["path", "Compare steps [1, 2] with steps [3, 100].", bad("path")],
  ["path", "Compare steps [1, 2] with steps [one half].", bad("path")],
  ["path", "Compare path memory for steps [1, 2].", bad("path")],
  ["path", "Calculate memory of steps [1, two, nonsense].", bad("path")],
  ["path", "Calculate memory of steps 1, two, nonsense.", bad("path")],
  ["path", `Calculate path memory for steps [${Array(25).fill("1").join(",")}].`, bad("path")],
  ["duality", "For the cycle use edges [1] and potentials [2].", bad("duality")],
  ["duality", "For the cycle use edges [1, 2] and potentials [2, 3, 4].", bad("duality")],
  ["duality", "For the cycle use edges [1, 2] and potentials [2, 100].", bad("duality")],
  ["duality", "For the cycle use [1, 2] and [2, 3].", bad("duality")],
  ["duality", "Do not compute the cycle with edges [1, 2] and potentials [2, 3].", null],
  ["sutra", "Read Sanskrit rule 6.1.77.8.", bad("sutra")],
  ["sutra", "Read 6.1.77 or 6.1.101; I have not chosen.", null],
  ["algebra", "The morphic maps have two and three as labels.", null],
];

// Numeric prefixes must not be mistaken for complete operands. These remain
// visible development cases, separate from any unseen evaluation material.
const expressionControls = [
  ["curvature", "Calculate the finite cubic response curvature with u equal to two plus three and v equal to one."],
  ["curvature", "Calculate the finite cubic response curvature with u equal to two times ten and v equal to three."],
  ["curvature", "Calculate the finite cubic response curvature with u equal to 2×3 and v equal to one."],
  ["curvature", "Calculate the finite cubic response curvature with u equal to two minus one and v equal to three."],
  ["curvature", "Calculate curvature for u equal to two squared and v equal to three."],
  ["curvature", "Calculate curvature for u equal to two to the power three and v equal to one."],
  ["curvature", "Cubic curvature mein u do guna das aur v teen lo."],
  ["curvature", "घन प्रतिक्रिया में u दो गुणा दस और v तीन लेकर वक्रता निकालिए।"],
  ["curvature", "घन प्रतिक्रिया में u दो में तीन जोड़कर और v एक लेकर वक्रता निकालिए।"],
  ["emk", "Compare the diagonal mirror and quarter-turn orders for x equal to two plus three and y equal to one."],
  ["emk", "EMK mein x do jama teen aur y ek lekar dono kram dikhao."],
  ["emk", "EMK में एक्स दो का वर्ग और वाई एक लेकर दोनों क्रम निकालिए।"],
  ["path", "Calculate the integer path memory for steps one, two and three times four."],
  ["path", "Calculate integer path memory for steps one through five."],
  ["path", "Path memory ke kadam ek, do guna paanch hain; nateeja batao."],
  ["path", "रास्ते के कदम एक, दो गुणा पाँच हैं; स्मृति निकालिए।"],
  ["duality", "For the closed directed cycle, use edges one, two times five and vertex potentials zero, zero and calculate the adjusted sum."],
  ["duality", "Band cycle mein edges ek, do guna paanch aur potentials shunya, shunya hain; yog batao."],
  ["duality", "बंद चक्र में किनारे एक, दो गुणा पाँच और विभव शून्य, शून्य हैं; नया योग निकालिए।"],
  ["curvature", "Calculate the finite cubic response curvature with u and v are both two, but v equal to three."],
  ["curvature", "For finite cubic curvature, u equal to three; u and v are both two."],
  ["curvature", "For finite cubic curvature, u and v are both two, but second coefficient equals four."],
  ["curvature", "For finite cubic curvature, u and v are both two, but v equals an unknown value."],
  ["curvature", "Cubic curvature mein u aur v dono do hain, lekin v teen lo."],
  ["curvature", "यू और वी दोनों दो हैं, लेकिन वी का मान तीन है; घन प्रतिक्रिया की वक्रता निकालिए।"],
  ["curvature", "For finite cubic curvature, u and v are both two, four."],
  ["curvature", "For finite cubic curvature, u and v are both two through five."],
];
negatives.push(...expressionControls.map(([topic, question]) => [topic, question, bad(topic)]));

if (process.argv.includes("--list-prompts")) {
  console.log(JSON.stringify({
    schema: "recognition-ai-exposed-development-prompts-v1",
    cases: [...positives, ...negatives].map(([, question], i) => ({
      id: `operand-${String(i + 1).padStart(3, "0")}`, question: question.normalize("NFC"),
    })),
  }, null, 2));
  process.exit(0);
}

for (const [topic, question, expected] of [...positives, ...negatives]) {
  assert.deepEqual(plain(extract(question, topic)), expected, question);
  assert.deepEqual(plain(extract(question.normalize("NFD"), topic)), expected, `NFD: ${question}`);
}
for (const text of [null, undefined, 3, {}, []]) assert.equal(extract(text, "curvature"), null);
console.log(`${positives.length} positive and ${negatives.length} negative operand cases passed in NFC and NFD; non-string inputs decline.`);

async function sdkChecks() {
  const sdk = await import(pathToFileURL(path.join(root, "spaces/recognition-framework-ai/recognition.mjs")));
  const cases = [
    [positives[0][1], "join", { surface: "yū" }],
    [positives[8][1], "reverse", { surface: "vī", pairs: [["u", "ī"], ["ū", "ī"]] }],
    [positives[11][1], "bell", { sign: -1, xx: -1, zz: 1 }],
    [positives[14][1], "curvature", { u: -2, v: 5, exact: "-5/162" }],
    [positives[21][1], "emk", { point: [2, -3], mirrorThenTurn: [-2, -3], turnThenMirror: [2, 3] }],
    [positives[25][1], "path", { paths: [{ steps: [1, 2], endpoint: 3, memory: 2 }, { steps: [3], endpoint: 3, memory: 0 }] }],
    [positives[30][1], "duality", { edges: [4, -1, 2], potentials: [3, 0, 5], adjusted: [1, 4, 0], before: 5, after: 5 }],
  ];
  for (const [question, topic, expected] of cases) {
    const actual = sdk.createSession({ language: "en" }).ask(question);
    assert.equal(actual.topic, topic, question);
    assert.equal(actual.status, "computed", question);
    assert.equal(actual.computed, true, question);
    assert.equal(actual.gate.decision, "ADMIT", question);
    for (const [key, value] of Object.entries(expected)) assert.deepEqual(actual.value[key], value, `${question}: ${key}`);
  }
  console.log(`${cases.length} exact natural-language SDK execution contracts passed.`);
  for (const [, question] of expressionControls) {
    const actual = sdk.createSession({ language: "en" }).ask(question);
    assert.equal(actual.computed, false, question);
    assert.equal(actual.value, null, question);
    assert.notEqual(actual.status, "computed", question);
    assert.equal(actual.gate.decision === "ADMIT" && actual.gate.action === "execute", false, question);
  }
  console.log(`${expressionControls.length} arithmetic-expression and duplicate-role SDK rejection controls passed.`);
}
if (process.argv.includes("--sdk")) sdkChecks().catch((e) => { console.error(e); process.exitCode = 1; });
