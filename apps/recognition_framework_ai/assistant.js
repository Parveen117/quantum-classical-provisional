/* The learned text route proposes a source or operator. Only typed inputs execute a calculation. */
const RecognitionAI = (() => {
  "use strict";
  const near = (a, b) => Math.abs(a - b) < 2e-10;
  const locale = (lang, en, hi) => (lang === "hi" ? hi : en);
  const pct = (x) => Number((100 * x).toFixed(3)) + "%";

  function makeRouter(model) {
    const vocab = new Map(model.vocab.map((word, i) => [word, i]));
    const stop = new Set(model.stop);
    return (text) => {
      const folded = Array.from(text.normalize("NFC").toLowerCase(), (c) => model.normalize[c] || c).join("");
      const words = (folded.match(/[a-z0-9\u0900-\u097f]+/g) || []).filter(
        (w) => w.length > 1 && !stop.has(w),
      );
      const keys = new Set();
      let known = 0;
      for (const w of words) {
        keys.add("w:" + w);
        if (vocab.has("w:" + w)) known++;
        if (w.length >= 3) {
          const padded = "^" + w + "$";
          for (let i = 0; i + 2 < padded.length; i++) keys.add("c:" + padded.slice(i, i + 3));
        }
      }
      const active = [];
      let norm = 0;
      for (const k of keys) {
        const i = vocab.get(k);
        if (i === undefined) continue;
        const value = model.idf[i] * (k.startsWith("w:") ? 2.5 : 0.45);
        active.push([i, value]);
        norm += value * value;
      }
      norm = Math.sqrt(norm) || 1;
      const scoreRow = (row) => active.reduce((sum, [i, v]) => sum + row[i] * v, 0) / norm;
      const scores = model.weights.map(scoreRow);
      const ranked = scores.map((s, i) => [s, i]).sort((a, b) => b[0] - a[0] || a[1] - b[1]);
      const [score, idx] = ranked[0],
        competitor = model.rejectWeights
          ? Math.max(ranked[1][0], scoreRow(model.rejectWeights))
          : ranked[1][0],
        margin = score - competitor;
      const p = model.policy;
      const accepted =
        score >= p.minScore &&
        margin >= p.minMargin &&
        known / Math.max(1, words.length) >= p.minKnownFraction;
      return { topic: accepted ? model.topics[idx] : null, score, margin };
    };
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
    const inverse = t.match(/^(?:reverse|ulta|उल्टा)\s+(\S+)$/u);
    if (inverse || (awaiting === "reverse" && sounds.has(t)))
      return { topic: "reverse", form: sounds.get(inverse ? inverse[1] : t) };

    const sign = t.match(
      /^(?:(?:prepare|simulate|run|banao)\s+(?:a\s+)?)?(?:bell|बेल)\s*(?:state\s+)?(plus|minus|positive|negative|\+|-|प्लस|माइनस)(?:\s+(?:state|pair|circuit|banao|dikhao|chalao|बनाओ|दिखाओ|please))*$/u,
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

  function makeAssistant(bundle, evidence, rows, theoryCorpus) {
    const route = makeRouter(bundle.router);
    const library = TheoryLibrary.create(theoryCorpus);
    const op = evidence.operators,
      cards = evidence.cards;
    const index = new Map(rows.map((r) => [r.id, r]));
    const sounds = new Map(
      Object.entries(op.sandhi.scripts).flatMap(([k, v]) => [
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
      };
      if (typeof question !== "string" || !question.trim() || question.length > 360)
        return {
          ...empty,
          method: "input",
          status: "invalid_input",
          title: L("Check the question", "Sawaal dekho"),
          text: L("Enter a question of 1–360 characters.", "1 se 360 aksharon ka sawaal do."),
        };
      const t = question
        .normalize("NFC")
        .trim()
        .replace(/−/g, "-")
        .replace(/[०-९]/g, (d) => String("०१२३४५६७८९".indexOf(d)))
        .replace(/[?!.।]+$/u, "")
        .trim();
      const backwards =
        /^(?:iska ulta|is ka ulta|reverse it|reverse that|what were its sources|uske mool swar)$/i.test(t);
      const sameRule =
        /^(?:kaunsa sutra|kaun sa sutra|which rule|which sutra|iska sutra|what rule was that)$/i.test(t);
      const followup = backwards || sameRule;
      const cmd = followup ? null : parseCommand(t, memory.awaiting, sounds);
      const routed = cmd?.topic || route(t).topic;
      if (!cmd && !followup && (
        !routed || (["recognition", "algebra", "calculus"].includes(routed) &&
          /\b(?:zero|shunya|cut|measurement|spacetime|gravity|physical|physics|experiment|interferometer|yang|mills|newton|rh|thermodynamic|quantum.classical)\b/iu.test(t))
      )) {
        const sourced = library.answer(t, lang);
        if (sourced) return sourced;
      }
      const topic = backwards ? "reverse" : sameRule ? "sutra" : routed;
      if (!topic) return empty;
      const card = cards[topic];
      const out = {
        ...empty,
        topic,
        title: card.title,
        text: card[lang] || card.en,
        source: card.source,
        also: card.also || null,
        evidence: card.evidence,
        method: followup ? "memory" : cmd ? "typed" : "learned",
        status: "source",
      };
      function requestInput(bad = false) {
        const hint = L(...prompts[topic]);
        return {
          ...out,
          status: bad ? "invalid_input" : "needs_input",
          memory: { awaiting: topic },
          text: bad ? L("I could not use those inputs.", "Diye gaye input se hisaab nahi chala.") : out.text,
          detail: hint,
        };
      }
      function computed(value, text, detail, nextMemory = {}) {
        return { ...out, status: "computed", computed: true, value, text, detail, memory: nextMemory };
      }
      if (followup && (backwards ? !memory.surface : !memory.rule)) {
        const next = requestInput();
        next.text = L(
          "First join a pair such as i + u to ask about that result. You can also enter a new input.",
          "Pichhle natije ka ulta ya sūtra jaanne ke liye pehle i + u jaisi jodi jodo. Naya input bhi de sakte ho.",
        );
        return next;
      }
      if (cmd?.invalid) return requestInput(true);
      if (!cmd && !followup) return prompts[topic] ? requestInput() : out;
      if (topic === "join") {
        const [a, b] = cmd.vowels;
        if (!op.sandhi.vowels.includes(a) || !op.sandhi.vowels.includes(b)) return requestInput(true);
        const r = PaniniLab.forward(op.sandhi, a, b);
        if (!r.agrees) throw Error("Independent join failed.");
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
        const { u, v } = cmd,
          ref = op.curvature.reference[u + "," + v];
        if (!ref) return requestInput(true);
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
  return { makeRouter, makeAssistant, pathMemory, curvatureProbability, bellResult, loopResult };
})();
