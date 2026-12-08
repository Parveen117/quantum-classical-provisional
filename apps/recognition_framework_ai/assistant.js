/* Intent proposes a bounded capability. Explicit typed or safely extracted
 * natural operands must pass the same final validation and evidence checks. */
const RecognitionAI = (() => {
  "use strict";
  const near = (a, b) => Math.abs(a - b) < 2e-10;
  const locale = (lang, en, hi) => (lang === "hi" ? hi : en);
  const pct = (x) => Number((100 * x).toFixed(3)) + "%";

  function makeRouter(model) {
    return RecognitionRouting.makeRouter(model);
  }

  // This is a finite relation, independently read from the declared two-rule slice.
  // It verifies the circuit's result; it does not expand the supported vowel domain.
  const sandhiVowels = ["i", "ī", "u", "ū"];
  const sandhiScripts = { i: "इ", "ī": "ई", u: "उ", "ū": "ऊ", vi: "वि", "vī": "वी", yu: "यु", "yū": "यू" };
  const sandhiCodes = { "ī": 0, "ū": 2, vi: 4, "vī": 5, yu: 6, "yū": 7 };
  function grammarPair(left, right) {
    const leftI = left === "i" || left === "ī", rightI = right === "i" || right === "ī";
    const same = leftI === rightI;
    return { surface: same ? (leftI ? "ī" : "ū") : (leftI ? "y" : "v") + right,
      rule: same ? "6.1.101" : "6.1.77" };
  }

  function gate(decision, scope, reason, checks = {}, action = "execute") {
    return { decision, scope, action, checks: { intent: null, source: null, operands: null, verification: null, ...checks }, reason };
  }

  // Synchronous UTF-8 SHA-256 keeps the offline browser/Node API dependency-free.
  // These digests bind packaged bytes to the build manifest; they do not establish
  // source authorship, philological correctness, or authenticity of the whole bundle.
  function sha256(text) {
    const bytes = [];
    for (const character of text) {
      let code = character.codePointAt(0);
      if (code >= 0xd800 && code <= 0xdfff) code = 0xfffd;
      if (code < 0x80) bytes.push(code);
      else if (code < 0x800) bytes.push(0xc0 | (code >> 6), 0x80 | (code & 63));
      else if (code < 0x10000) bytes.push(0xe0 | (code >> 12), 0x80 | ((code >> 6) & 63), 0x80 | (code & 63));
      else bytes.push(0xf0 | (code >> 18), 0x80 | ((code >> 12) & 63), 0x80 | ((code >> 6) & 63), 0x80 | (code & 63));
    }
    const bitLength = bytes.length * 8, high = Math.floor(bitLength / 0x100000000), low = bitLength >>> 0;
    bytes.push(0x80);
    while (bytes.length % 64 !== 56) bytes.push(0);
    for (let shift = 24; shift >= 0; shift -= 8) bytes.push((high >>> shift) & 255);
    for (let shift = 24; shift >= 0; shift -= 8) bytes.push((low >>> shift) & 255);
    const constants = [
      0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
      0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
      0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
      0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
      0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
      0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
      0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
      0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2,
    ];
    const state = [0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19];
    const rotate = (word, count) => (word >>> count) | (word << (32 - count));
    const words = new Uint32Array(64);
    for (let block = 0; block < bytes.length; block += 64) {
      for (let i = 0; i < 16; i++) {
        const offset = block + 4 * i;
        words[i] = (bytes[offset] << 24) | (bytes[offset + 1] << 16) | (bytes[offset + 2] << 8) | bytes[offset + 3];
      }
      for (let i = 16; i < 64; i++) {
        const x = words[i - 15], y = words[i - 2];
        const s0 = rotate(x, 7) ^ rotate(x, 18) ^ (x >>> 3);
        const s1 = rotate(y, 17) ^ rotate(y, 19) ^ (y >>> 10);
        words[i] = (words[i - 16] + s0 + words[i - 7] + s1) >>> 0;
      }
      let [a, b, c, d, e, f, g, h] = state;
      for (let i = 0; i < 64; i++) {
        const s1 = rotate(e, 6) ^ rotate(e, 11) ^ rotate(e, 25), choose = (e & f) ^ (~e & g);
        const first = (h + s1 + choose + constants[i] + words[i]) >>> 0;
        const s0 = rotate(a, 2) ^ rotate(a, 13) ^ rotate(a, 22), majority = (a & b) ^ (a & c) ^ (b & c);
        const second = (s0 + majority) >>> 0;
        h = g; g = f; f = e; e = (d + first) >>> 0;
        d = c; c = b; b = a; a = (first + second) >>> 0;
      }
      for (const [i, value] of [a, b, c, d, e, f, g, h].entries()) state[i] = (state[i] + value) >>> 0;
    }
    return state.map((word) => word.toString(16).padStart(8, "0")).join("");
  }

  function evidenceObligation(bundle, evidence, rows, topic, fingerprint) {
    const contracts = evidence?.contracts, card = evidence?.cards?.[topic];
    const missing = (reason, scope = null) => gate("INCOMPLETE", scope, reason, { intent: true });
    const invalid = (reason, scope = null) => gate("INVALID", scope, reason, { intent: true, source: false });
    if (contracts == null) return missing("missing_contract");
    if (contracts.schema !== "recognition-framework-evidence-contract-v1" || !contracts.topics ||
        contracts.protocolSource !== bundle.sourcePins?.rk + "theorum/morphic_recognition/RNKE_PROOF_PROTOCOL.md")
      return invalid("malformed_contract");
    const contract = contracts.topics[topic];
    if (contract == null) return missing("missing_topic_contract");
    const scope = typeof contract.scope === "string" ? contract.scope : null;
    const kind = topic === "sutra" ? "lookup" : ["recognition", "algebra", "calculus"].includes(topic) ? "source" : "operator";
    if (!scope || contract.kind !== kind ||
        !Array.isArray(contract.requirements) || !contract.requirements.length ||
        contract.requirements.some((item) => typeof item !== "string" || !item))
      return invalid("malformed_topic_contract", scope);
    if (card == null) return missing("missing_source_card", scope);
    if (typeof card !== "object") return invalid("malformed_source_card", scope);
    for (const key of ["title", "en", "evidence", "source"]) {
      if (card[key] == null || card[key] === "") return missing("missing_source_" + key, scope);
      if (typeof card[key] !== "string") return invalid("malformed_source_card", scope);
    }
    const pin = bundle.sourcePins?.[contract.repository];
    if (typeof contract.source !== "string" || typeof pin !== "string" ||
        !/^https:\/\/github\.com\/[^/]+\/[^/]+\/blob\/[0-9a-f]{40}\/$/.test(pin) ||
        !contract.source.startsWith(pin) || contract.source === pin ||
        contract.source.slice(pin.length).split("/").some((p) => p === ".." || p === ".") ||
        card.source !== contract.source)
      return invalid("source_binding_mismatch", scope);

    const op = evidence.operators;
    if (topic === "join" || topic === "reverse") {
      const s = op?.sandhi;
      if (!s || s.vowels == null || s.scripts == null || s.surfaceCodes == null ||
          s.model?.classifiers == null || s.join?.gates == null || s.join?.reference == null ||
          (topic === "reverse" && s.searches == null)) return missing("missing_operator_evidence", scope);
      if (!Array.isArray(s.vowels) || s.vowels.length !== 4 ||
          s.vowels.some((v, i) => v !== sandhiVowels[i]) ||
          Object.entries(sandhiScripts).some(([key, value]) => s.scripts[key] !== value) ||
          Object.entries(sandhiCodes).some(([key, value]) => s.surfaceCodes[key] !== value) ||
          !Array.isArray(s.join.gates) || !Array.isArray(s.join.reference) || s.join.reference.length !== 16)
        return invalid("malformed_sandhi_evidence", scope);
      if (["00", "01", "10", "11"].some((key) => s.model.classifiers[key] == null) ||
          (topic === "reverse" && Object.keys(sandhiCodes).some((key) => s.searches[key] == null)))
        return missing("missing_operator_evidence", scope);
      if (topic === "join" && !["6.1.101", "6.1.77"].every((id) => rows.some((r) => r?.id === id && typeof r.sanskrit === "string" && r.sanskrit.length)))
        return missing("missing_rule_record", scope);
    }
    if (topic === "sutra") {
      if (!rows.length) return missing("missing_witness", scope);
      if (rows.length !== 3983 || rows.some((r) => !r || !/^\d+\.\d+\.\d+$/.test(r.id) ||
          typeof r.sanskrit !== "string" || !r.sanskrit || !Number.isSafeInteger(r.line) || r.line < 2))
        return invalid("malformed_witness", scope);
    }
    if (topic === "bell") {
      if (!op?.bell || op.bell["1"] == null || op.bell["-1"] == null) return missing("missing_operator_evidence", scope);
      if (![op.bell["1"], op.bell["-1"]].every(Array.isArray)) return invalid("malformed_operator_evidence", scope);
    }
    if (topic === "curvature") {
      if (!op?.curvature?.reference || !bundle.curvatureModel?.phase_steps || !bundle.curvatureModel?.entanglers)
        return missing("missing_operator_evidence", scope);
      if (!Array.isArray(bundle.curvatureModel.phase_steps) || bundle.curvatureModel.phase_steps.length !== 5 ||
          !bundle.curvatureModel.phase_steps.every(Number.isFinite) || !Array.isArray(bundle.curvatureModel.entanglers))
        return invalid("malformed_operator_evidence", scope);
    }
    const bindings = bundle.evidenceBindings;
    const required = [["cards", bindings?.cards?.[topic]], ["contracts", bindings?.contracts?.[topic]]];
    if (topic === "join" || topic === "sutra") required.push(["witness", bindings?.witness]);
    for (const [kind, expected] of required) {
      if (expected == null) return missing("missing_" + kind + "_digest", scope);
      if (typeof expected !== "string" || !/^[0-9a-f]{64}$/.test(expected)) return invalid("malformed_evidence_digest", scope);
      try {
        if (fingerprint(kind, topic) !== expected) return invalid(kind + "_digest_mismatch", scope);
      } catch (error) {
        return invalid("unserializable_evidence", scope);
      }
    }
    return gate("ADMIT", scope, "source_bound", { intent: true, source: true }, contract.kind);
  }

  function bellResult(gates) {
    const compatible = gates.map(([g, ...qs]) => [g === "z" ? "p2" : g, ...qs]);
    const z = PaniniLab.run(2, compatible);
    const x = PaniniLab.run(2, [...compatible, ["h", 0], ["h", 1]]);
    const parity = (s) => s[0] + s[3] - s[1] - s[2];
    return { p00: z[0], p11: z[3], xx: parity(x), zz: parity(z) };
  }

  function curvatureProbability(u, v, model) {
    const amps = new Float64Array(16);
    amps[0] = 1;
    function rotate(q, steps) {
      const a = (Math.PI * steps) / 64,
        cos = Math.cos(a),
        sin = Math.sin(a),
        mask = 1 << q;
      for (let i = 0; i < amps.length; i++) {
        if (i & mask) continue;
        const j = i | mask,
          x = amps[i],
          y = amps[j];
        amps[i] = cos * x - sin * y;
        amps[j] = sin * x + cos * y;
      }
    }
    const p = model.phase_steps;
    rotate(0, 16 + 2 * u + p[0]);
    rotate(1, 16 + 2 * v + p[1]);
    rotate(2, p[2]);
    rotate(3, p[3]);
    for (const [control, target] of model.entanglers) {
      for (let i = 0; i < 16; i++) {
        if (!(i & (1 << control)) || i & (1 << target)) continue;
        const j = i | (1 << target);
        [amps[i], amps[j]] = [amps[j], amps[i]];
      }
    }
    rotate(3, p[4]);
    return amps.slice(8).reduce((s, a) => s + a * a, 0);
  }

  function pathMemory(steps) {
    let endpoint = 0,
      memory = 0,
      squares = 0;
    for (const b of steps) {
      memory += endpoint * b;
      endpoint += b;
      squares += b * b;
    }
    if (2 * memory !== endpoint * endpoint - squares) throw Error("Integer cocycle check failed.");
    return { endpoint, memory };
  }

  function responseFraction(u, v) {
    const numerator = u * v;
    let a = Math.abs(numerator),
      b = 324;
    while (b) [a, b] = [b, a % b];
    const denominator = 324 / a;
    return denominator === 1 ? String(numerator / a) : numerator / a + "/" + denominator;
  }

  const prompts = {
    join: ["Enter two vowels, for example i + ū.", "Do swar do, jaise i + ū."],
    reverse: ["Which sound should I split? Try yū.", "Kis dhwani ko kholun? Jaise yū."],
    sutra: [
      "Enter a number such as 6.1.77, or search with sutra गुणः.",
      "6.1.77 jaisa number do, ya sutra गुणः likho.",
    ],
    bell: ["Which state should I prepare, plus or minus?", "Kaunsi jodi banaun, plus ya minus?"],
    curvature: [
      "Give u and v in that order, for example -3,5. Both must be nonzero integers from −7 to 7.",
      "Pehle u, phir v do, jaise -3,5. Dono −7 se 7 tak ke nonzero poore ank hon.",
    ],
    path: [
      "Enter steps such as 1,2 vs 3. Each path accepts up to 24 integers from −99 to 99.",
      "Kadam do, jaise 1,2 vs 3. Har raaste mein −99 se 99 tak ke 24 ank chalenge.",
    ],
    emk: [
      "Enter a point such as (2,1), using integers from −100 to 100.",
      "(2,1) jaisa point do. Dono ank −100 se 100 tak ke hon.",
    ],
    duality: [
      "Enter directed edge readings and vertex potentials, for example loop 4,-1,2 | 3,0,5. Use equally long lists of 2–24 integers from −99 to 99.",
      "Chakkar ki edges aur vertices ke potential do, jaise loop 4,-1,2 | 3,0,5. Dono taraf −99 se 99 tak ke 2–24 ank hon, aur ginti barabar ho.",
    ],
  };

  function integerList(text) {
    if (!/^[+-]?\d+(?:\s*,\s*[+-]?\d+)*$/u.test(text)) return null;
    const numbers = text.split(",").map(Number);
    return numbers.length <= 24 && numbers.every((x) => Number.isSafeInteger(x) && Math.abs(x) <= 99)
      ? numbers
      : null;
  }

  function loopResult(edges, potentials) {
    const adjusted = edges.map((edge, i) => edge + potentials[(i + 1) % edges.length] - potentials[i]);
    const sum = (xs) => xs.reduce((a, b) => a + b, 0);
    const before = sum(edges),
      after = sum(adjusted);
    if (before !== after) throw Error("Closed-loop total failed exact verification.");
    return { edges, potentials, adjusted, before, after };
  }

  function parseCommand(text, awaiting, sounds) {
    const t = text.toLowerCase();
    const invalid = (topic) => ({ topic, invalid: true });
    const pair = t.match(
      /^(?:(?:please join|join|sandhi|jodo|संधि)\s+)?([a-zāīūṛṝḷ\u0900-\u097f]+)\s*\+\s*([a-zāīūṛṝḷ\u0900-\u097f]+)$/u,
    );
    if (pair) return { topic: "join", vowels: pair.slice(1).map((v) => sounds.get(v)) };
    const number = t.match(/^(?:(?:s[uū]tra|सूत्र)\s+)?(\d+\.\d+\.\d+)$/u);
    if (number) return { topic: "sutra", number: number[1] };
    const search = t.match(/^(?:s[uū]tra|सूत्र)\s+([\u0900-\u097f]{2,})$/u);
    if (search) return { topic: "sutra", term: search[1] };
    if (/^(?:s[uū]tra|सूत्र)\s+\d/u.test(t)) return invalid("sutra");
    const inverse = t.match(/^(?:reverse|ulta|उल्टा|विच्छेद)\s+(\S+)$/u);
    if (inverse || (awaiting === "reverse" && sounds.has(t)))
      return { topic: "reverse", form: sounds.get(inverse ? inverse[1] : t) };

    const sign = t.match(
      /^(?:(?:prepare|simulate|run|banao)\s+(?:a\s+)?)?(?:bell|बेल)\s*(?:(?:state|अवस्था)\s+)?(plus|minus|positive|negative|\+|-|प्लस|माइनस)(?:\s+(?:state|pair|circuit|banao|dikhao|chalao|बनाओ|दिखाओ|please))*$/u,
    );
    const signOnly = awaiting === "bell" && /^(?:plus|minus|positive|negative|\+|-|प्लस|माइनस)$/u.test(t);
    if (sign || signOnly)
      return { topic: "bell", sign: /^(?:minus|negative|-|माइनस)$/u.test(sign ? sign[1] : t) ? -1 : 1 };

    const coords = /^\(?\s*([+-]?\d+)\s*,\s*([+-]?\d+)\s*\)?$/u;
    const pairOfNumbers = (s) => {
      if (s.startsWith("(") !== s.endsWith(")")) return null;
      return s.match(coords)?.slice(1).map(Number);
    };
    if (/\b[uv]\s*=/u.test(t)) {
      const labels = t.match(/^([uv])\s*=\s*([+-]?\d+)(?:\s*[,;]\s*|\s+)([uv])\s*=\s*([+-]?\d+)$/u);
      if (!labels || labels[1] === labels[3]) return invalid("curvature");
      const values = { [labels[1]]: Number(labels[2]), [labels[3]]: Number(labels[4]) };
      return { topic: "curvature", u: values.u, v: values.v };
    }
    if (awaiting === "curvature" && /^[+(\d-]/u.test(t)) {
      const values = pairOfNumbers(t);
      if (values) return { topic: "curvature", u: values[0], v: values[1] };
      if (!t.includes("|")) return invalid("curvature");
    }
    const point = t.match(/^(?:emk|ईएमके)(?:\s+(?:point|बिंदु))?\s*(\(.*)$/u);
    if (point || (awaiting === "emk" && /^[+(\d-]/u.test(t))) {
      const values = pairOfNumbers(point ? point[1] : t);
      return values ? { topic: "emk", point: values } : invalid("emk");
    }
    const path = t.match(/^(?:path|raasta|rasta|रास्ता)\s*:?\s*([+\d-].*)$/u);
    if (path || (awaiting === "path" && /^[+\d-]/u.test(t) && !t.includes("|"))) {
      const groups = (path ? path[1] : t).split(/\s+(?:vs\.?|versus|aur)\s+/u).map(integerList);
      return groups.length <= 2 && groups.every(Boolean) ? { topic: "path", groups } : invalid("path");
    }
    const loop = t.match(/^loop\s*:?\s*([+\d-].*)$/u);
    if (loop || (awaiting === "duality" && t.includes("|"))) {
      const lists = (loop ? loop[1] : t).split("|").map((s) => integerList(s.trim()));
      if (
        lists.length !== 2 ||
        !lists[0] ||
        !lists[1] ||
        lists[0].length < 2 ||
        lists[0].length !== lists[1].length
      )
        return invalid("duality");
      return { topic: "duality", edges: lists[0], potentials: lists[1] };
    }
    return null;
  }

  function validOperands(command) {
    const integers = (xs, limit, minimum = 1, maximum = 24) => Array.isArray(xs) &&
      xs.length >= minimum && xs.length <= maximum && xs.every((x) => Number.isSafeInteger(x) && Math.abs(x) <= limit);
    switch (command.topic) {
      case "join": return Array.isArray(command.vowels) && command.vowels.length === 2 &&
        command.vowels.every((v) => sandhiVowels.includes(v));
      case "reverse": return Object.hasOwn(sandhiCodes, command.form);
      case "sutra": return typeof command.number === "string" && /^\d+\.\d+\.\d+$/u.test(command.number) ||
        typeof command.term === "string" && /^[\u0900-\u097f]{2,}$/u.test(command.term);
      case "bell": return command.sign === 1 || command.sign === -1;
      case "curvature": return integers([command.u, command.v], 7, 2, 2) && command.u !== 0 && command.v !== 0;
      case "emk": return integers(command.point, 100, 2, 2);
      case "path": return Array.isArray(command.groups) && command.groups.length >= 1 && command.groups.length <= 2 &&
        command.groups.every((xs) => integers(xs, 99));
      case "duality": return integers(command.edges, 99, 2) && integers(command.potentials, 99, 2) &&
        command.edges.length === command.potentials.length;
      default: return false;
    }
  }

  function makeAssistant(bundle, evidence, rows) {
    const route = makeRouter(bundle.router);
    const op = evidence?.operators || {},
      cards = evidence?.cards || {};
    rows = Array.isArray(rows) ? rows : [];
    const index = new Map(rows.filter((r) => r && typeof r.id === "string").map((r) => [r.id, r]));
    // Packaged evidence is private to the SDK. Cache only each required digest;
    // a missing unrelated topic does not block a supported request.
    const fingerprints = new Map();
    function fingerprint(kind, topic) {
      const key = kind === "witness" ? kind : kind + ":" + topic;
      if (!fingerprints.has(key)) {
        const value = kind === "witness"
          ? rows.map(({ id, sanskrit, line }) => ({ id, sanskrit, line }))
          : kind === "cards" ? cards[topic] : evidence.contracts.topics[topic];
        fingerprints.set(key, sha256(JSON.stringify(value)));
      }
      return fingerprints.get(key);
    }
    const sounds = new Map(
      Object.entries(sandhiScripts).flatMap(([k, v]) => [
        [k, k],
        [v, k],
      ]),
    );

    function reply(question, memory = {}, lang = "en") {
      const L = (en, hi) => locale(lang, en, hi);
      const empty = {
        topic: null,
        method: "learned",
        status: "unsupported",
        computed: false,
        value: null,
        title: L("Outside this model", "Model ki seema"),
        text: L(
          "I could not match this question to a supported source or calculation.",
          "Is sawaal ke liye bharosemand source ya calculation nahi mili.",
        ),
        detail: "",
        source: null,
        memory: {},
        gate: gate("REJECT", null, "unsupported_intent", { intent: false }),
      };
      if (typeof question !== "string" || !question.trim() || question.length > 360)
        return {
          ...empty,
          method: "input",
          status: "invalid_input",
          title: L("Check the question", "Sawaal dekho"),
          text: L("Enter a question of 1–360 characters.", "1 se 360 aksharon ka sawaal do."),
          gate: gate("INVALID", null, "invalid_question", { intent: false, operands: false }),
        };
      const t = question
        .normalize("NFC")
        .trim()
        .replace(/−/g, "-")
        .replace(/[०-९]/g, (d) => String("०१२३४५६७८९".indexOf(d)))
        .replace(/[?!.।]+$/u, "")
        .trim();
      const backwards =
        /^(?:iska ulta|is ka ulta|reverse it|reverse that|what were its sources|uske mool swar|इसका उल्टा|इसके मूल स्वर|इसका विच्छेद)$/i.test(t);
      const sameRule =
        /^(?:kaunsa sutra|kaun sa sutra|which rule|which sutra|iska sutra|what rule was that|कौन सा सूत्र|कौन सा नियम|इसका सूत्र)$/i.test(t);
      const followup = backwards || sameRule;
      const typed = followup ? null : parseCommand(t, memory.awaiting, sounds);
      // A successful legacy command is anchored. Broad malformed-command
      // detection must not swallow a complete natural request or bypass its
      // scope/ambiguity check merely because it contains u= or a sutra ID.
      const exactTyped = typed && !typed.invalid;
      const routed = followup || exactTyped ? null : route(question);
      const semanticBlock = routed && (routed.reason === "ambiguous_intent" || routed.reason === "excluded_intent" ||
        (routed.reason === "unsupported_scope" && routed.intent.rules.length > 0));
      let inputMode = followup ? "memory" : exactTyped ? "typed" : "topic";
      let cmd = exactTyped ? typed : null;
      if (!followup && !exactTyped && !semanticBlock && routed?.topic) {
        let extracted;
        try { extracted = RecognitionOperands.extract(question, routed.topic); }
        catch (error) { extracted = { topic: routed.topic, invalid: true }; }
        if (extracted !== null) {
          cmd = extracted && typeof extracted === "object" && !Array.isArray(extracted) && extracted.topic === routed.topic
            ? extracted : { topic: routed.topic, invalid: true };
          inputMode = "natural";
        }
      }
      // Preserve the legacy method for an already-recognised malformed typed
      // command when both parsers agree that its operands are invalid.
      if (typed?.invalid && cmd?.invalid && typed.topic === cmd.topic) { cmd = typed; inputMode = "typed"; }
      if (!cmd && typed?.invalid && !semanticBlock) { cmd = typed; inputMode = "typed"; }
      const topic = backwards ? "reverse" : sameRule ? "sutra" : cmd?.topic || routed?.topic;
      if (!topic) return {
        ...empty,
        ...(routed?.reason === "ambiguous_intent" ? {
          text: routed.intent.rules.some((rule) => rule.startsWith("sandhi-"))
            ? L("Please choose one direction: combine two vowels into a sound, or recover the possible vowel pairs of a sound.",
                "Ek disha chuniye: do swar jodkar dhwani chahiye, ya dhwani ke sambhavit mool jode?")
            : L("Please give one consistent request, including the direction or topic you want.",
                "Ek spasht sawaal dijiye: kis disha ya vishay par kaam chahiye, aur kya karna hai?"),
        } : {}),
        gate: gate(routed?.reason === "ambiguous_intent" ? "INCOMPLETE" : "REJECT", null,
          routed?.reason || "unsupported_intent", { intent: false }),
      };
      const obligation = evidenceObligation(bundle, evidence, rows, topic, fingerprint);
      const method = followup ? "memory" : inputMode === "typed" ? "typed" :
        inputMode === "natural" || routed?.decisionMethod === "intent" ? "intent" : "learned";
      if (obligation.decision !== "ADMIT") return {
        ...empty, topic, method, gate: obligation,
        text: L("The required source or operator evidence is unavailable or inconsistent.",
          "Zaroori source ya operator evidence adhura hai ya aapas mein nahi milta."),
      };
      const card = cards[topic];
      const out = {
        ...empty,
        topic,
        title: card.title,
        text: card[lang] || card.en,
        source: card.source,
        also: card.also || null,
        evidence: card.evidence,
        method,
        inputMode,
        status: "source",
        gate: gate("ADMIT", obligation.scope, "scoped_source", { intent: true, source: true, operands: true, verification: true }, "source"),
      };
      function requestInput(bad = false) {
        const hint = L(...prompts[topic]);
        return {
          ...out,
          status: bad ? "invalid_input" : "needs_input",
          memory: { awaiting: topic },
          text: bad ? L("I could not use those inputs.", "Diye gaye input se hisaab nahi chala.") : out.text,
          detail: hint,
          gate: gate(bad ? "INVALID" : "INCOMPLETE", obligation.scope,
            bad ? "invalid_operands" : "missing_operands", { intent: true, source: true, operands: false }),
        };
      }
      function computed(value, text, detail, nextMemory = {}) {
        return { ...out, status: "computed", computed: true, value, text, detail, memory: nextMemory,
          gate: gate("ADMIT", obligation.scope, "verified_finite_operator",
            { intent: true, source: true, operands: true, verification: true }) };
      }
      try {
      if (followup && (backwards ? !memory.surface : !memory.rule)) {
        const next = requestInput();
        next.text = L(
          "First join a pair such as i + u to ask about that result. You can also enter a new input.",
          "Pichhle natije ka ulta ya sūtra jaanne ke liye pehle i + u jaisi jodi jodo. Naya input bhi de sakte ho.",
        );
        return next;
      }
      if (cmd && (cmd.invalid || !validOperands(cmd))) return requestInput(true);
      if (!cmd && !followup) return prompts[topic] ? requestInput() : out;
      if (topic === "join") {
        const [a, b] = cmd.vowels;
        if (!op.sandhi.vowels.includes(a) || !op.sandhi.vowels.includes(b)) return requestInput(true);
        const r = PaniniLab.forward(op.sandhi, a, b);
        const grammatical = grammarPair(a, b);
        if (!r.agrees || r.surface !== grammatical.surface || r.rule !== grammatical.rule)
          throw Error("Independent join failed.");
        const next = { surface: r.surface, rule: r.rule };
        return computed(
          { left: a, right: b, ...next },
          a + " + " + b + " → " + r.surface + " (" + op.sandhi.scripts[r.surface] + ")",
          L("Predicted rule ", "Chuna hua niyam ") +
            r.rule +
            " · " +
            index.get(r.rule).sanskrit +
            L(
              ". The 7-qubit join verified the 4-qubit prediction.",
              ". Saat-qubit circuit ne chaar-qubit prediction ki jaanch ki.",
            ),
          next,
        );
      }
      if (topic === "reverse") {
        const form = backwards ? memory.surface : cmd.form;
        if (!Object.hasOwn(op.sandhi.surfaceCodes, form)) return requestInput(true);
        const r = PaniniLab.reverse(op.sandhi, form);
        if (!r.agrees) throw Error("Independent reverse search failed.");
        if (r.candidates.length !== 16 || r.candidates.some((c, i) => {
          const left = sandhiVowels[i >> 2], right = sandhiVowels[i & 3];
          const expected = grammarPair(left, right), forward = PaniniLab.forward(op.sandhi, left, right);
          return c.left !== left || c.right !== right || c.match !== (expected.surface === form) ||
            !forward.agrees || forward.surface !== expected.surface || forward.rule !== expected.rule;
        })) throw Error("Reverse antecedents failed the independent forward relation.");
        const pairs = r.candidates.filter((c) => c.match).map((c) => [c.left, c.right]);
        const next =
          memory.surface === form && memory.rule ? { surface: form, rule: memory.rule } : { surface: form };
        return computed(
          { surface: form, pairs, hitProbability: r.exact },
          form + " (" + op.sandhi.scripts[form] + ") ← " + pairs.map((p) => p.join(" + ")).join(" / "),
          L(
            "One Grover step gives a total valid-pair probability of ",
            "Ek Grover step ke baad sahi jodi ki kul chance ",
          ) +
            r.exact +
            " (" +
            pct(r.hitMass) +
            ").",
          next,
        );
      }
      if (topic === "sutra") {
        const number = sameRule ? memory.rule : cmd.number;
        const matches = number
          ? index.has(number)
            ? [index.get(number)]
            : []
          : PaniniLab.findSutras(rows, cmd.term);
        if (!matches.length)
          return {
            ...out,
            status: "not_found",
            value: { count: 0, records: [] },
            text: L("No matching entry in the pinned witness.", "Is pāṭh mein yeh entry nahi mili."),
            gate: gate("INCOMPLETE", obligation.scope, "no_matching_record",
              { intent: true, source: true, operands: true, verification: false }, "lookup"),
          };
        const records = matches
          .slice(0, 4)
          .map(({ id, sanskrit, line }) => ({ id, sanskrit, source: card.source + "#L" + line }));
        return {
          ...out,
          status: "lookup",
          value: { count: matches.length, records },
          source: records[0].source,
          text: records.map((r) => r.id + " · " + r.sanskrit).join("\n"),
          detail:
            L("Matching records: ", "Milte hue records: ") +
            matches.length +
            " · Nīleśh Bodas / ashtadhyayi.com.",
          memory: sameRule ? { surface: memory.surface, rule: memory.rule } : {},
          gate: gate("ADMIT", obligation.scope, "pinned_record_found",
            { intent: true, source: true, operands: true, verification: true }, "lookup"),
        };
      }
      if (topic === "bell") {
        const sign = cmd.sign,
          gates = op.bell[String(sign)],
          r = bellResult(gates);
        if (!near(r.xx, sign) || !near(r.zz, 1) || !near(r.p00 + r.p11, 1))
          throw Error("Bell stabilizer check failed.");
        return computed(
          { sign, xx: sign, zz: 1, p00: r.p00, p11: r.p11, gates: gates.map((g) => [...g]) },
          "Bell " + (sign === -1 ? "−" : "+") + " · P(00) = " + pct(r.p00) + ", P(11) = " + pct(r.p11),
          gates.map(([g, ...qs]) => g.toUpperCase() + "(" + qs.join(",") + ")").join(" → ") +
            " · ⟨XX⟩ = " +
            (sign === 1 ? "+1" : "−1") +
            ", ⟨ZZ⟩ = +1.",
        );
      }
      if (topic === "curvature") {
        const { u, v } = cmd;
        if (![u, v].every((n) => Number.isSafeInteger(n) && n !== 0 && Math.abs(n) <= 7)) return requestInput(true);
        const ref = op.curvature.reference[u + "," + v];
        if (!ref) return { ...empty, topic, method,
          gate: gate("INCOMPLETE", obligation.scope, "missing_reference_result", { intent: true, source: true, operands: true }),
          text: L("The required reference result is missing.", "Zaroori reference natija uplabdh nahi hai.") };
        const p = curvatureProbability(u, v, bundle.curvatureModel),
          exact = responseFraction(u, v);
        if (!near(p, ref.p) || exact !== ref.curvature) throw Error("Native curvature check failed.");
        return computed(
          { u, v, exact, probabilityNegative: p },
          L("Selected response curvature = ", "Is model ki response curvature = ") + exact,
          L(
            "Four-qubit model probability of a negative sign: ",
            "Chaar-qubit model mein negative sign ki chance: ",
          ) +
            pct(p) +
            L(". Exact finite-family value: uv/324.", ". Is finite family ka exact maan uv/324 hai."),
        );
      }
      if (topic === "path") {
        const paths = cmd.groups.map((steps) => ({ steps, ...pathMemory(steps) }));
        return computed(
          { paths },
          paths
            .map(
              (p) =>
                p.steps.join(", ") +
                " → " +
                L("endpoint ", "antim point ") +
                p.endpoint +
                ", memory " +
                p.memory,
            )
            .join("\n"),
          L(
            "Each new step adds previous endpoint × step to memory. The closed-form check agrees.",
            "Har kadam par pichhla point × kadam memory mein jodo. Alag hisaab se bhi yahi natija milta hai.",
          ),
        );
      }
      if (topic === "emk") {
        const [x, y] = cmd.point;
        if (![x, y].every((n) => Number.isSafeInteger(n) && Math.abs(n) <= 100)) return requestInput(true);
        const rk = [-x, y],
          kr = [x, -y];
        const mirror = ([a, b]) => [b, a], turn = ([a, b]) => [-b, a];
        if (!turn(mirror([x, y])).every((n, i) => n === rk[i]) ||
            !mirror(turn([x, y])).every((n, i) => n === kr[i])) throw Error("EMK composition check failed.");
        return computed(
          { point: [x, y], mirrorThenTurn: rk, turnThenMirror: kr },
          "R(K(" +
            x +
            "," +
            y +
            ")) = (" +
            rk.join(",") +
            ")\nK(R(" +
            x +
            "," +
            y +
            ")) = (" +
            kr.join(",") +
            ")",
          L(
            "K swaps coordinates. R turns 90° counterclockwise. Here RK = −KR.",
            "K coordinates badalta hai. R baayen 90° ghumata hai. Is plane mein RK = −KR.",
          ),
        );
      }
      if (topic !== "duality") throw Error("No operator implements this command.");
      const result = loopResult(cmd.edges, cmd.potentials);
      return computed(
        result,
        L("Adjusted edges: ", "Badli hui edges: ") +
          result.adjusted.join(", ") +
          "\n" +
          L("Loop total before and after: ", "Pehle aur baad chakkar ka jod: ") +
          result.before +
          " → " +
          result.after,
        L(
          "Each edge gains the potential at its end minus that at its start. These differences cancel around the closed cycle.",
          "Har edge mein agle aur pichhle vertex ke potential ka fark judta hai. Band chakkar mein in farkon ka jod zero hota hai.",
        ),
      );
      } catch (error) {
        return { ...empty, topic, method,
          text: L("The calculation did not pass its independent evidence checks.",
            "Calculation apni alag evidence jaanch pass nahi kar saka."),
          gate: gate("REJECT", obligation.scope, "verification_failed",
            { intent: true, source: true, operands: true, verification: false }) };
      }
    }

    function createSession(language = "hi") {
      function check(lang) {
        if (lang !== "hi" && lang !== "en") throw RangeError("Use hi (Hinglish) or en (English).");
      }
      check(language);
      let memory = {};
      return {
        ask(question, lang = language) {
          check(lang);
          const previous = memory;
          memory = {};
          const result = reply(question, previous, lang);
          memory = { ...result.memory };
          return result;
        },
        clear() {
          memory = {};
        },
      };
    }
    return { reply, route, createSession };
  }
  return { makeRouter, makeAssistant, pathMemory, curvatureProbability, bellResult, loopResult, sha256 };
})();
