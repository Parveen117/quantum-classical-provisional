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
      const scores = model.weights.map((row) => active.reduce((sum, [i, v]) => sum + row[i] * v, 0) / norm);
      const ranked = scores.map((s, i) => [s, i]).sort((a, b) => b[0] - a[0] || a[1] - b[1]);
      const [score, idx] = ranked[0],
        margin = score - ranked[1][0];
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

  function parsePath(text) {
    const m = text.match(
      /(?:^|\b)(?:path|raasta|rasta)\s*:?\s*(-?\d+(?:\s*,\s*-?\d+)*)(?:\s+(?:vs\.?|versus|aur)\s+(-?\d+(?:\s*,\s*-?\d+)*))?\s*[?.!]?$/i,
    );
    if (!m) return null;
    const groups = m
      .slice(1)
      .filter(Boolean)
      .map((g) => g.split(",").map((s) => Number(s.trim())));
    if (groups.some((g) => g.length > 24 || g.some((n) => !Number.isSafeInteger(n) || Math.abs(n) > 99)))
      return null;
    return groups;
  }

  function makeAssistant(bundle, evidence, rows) {
    const route = makeRouter(bundle.router);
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
      const t = question
        .normalize("NFC")
        .trim()
        .replace(/−/g, "-")
        .replace(/[०-९]/g, (d) => String("०१२३४५६७८९".indexOf(d)));
      const L = (en, hi) => locale(lang, en, hi);
      const selected = route(t);
      let topic = selected.topic,
        method = "learned";
      const pair = t.match(/([a-zāīūṛṝḷ\u0900-\u097f]+)\s*\+\s*([a-zāīūṛṝḷ\u0900-\u097f]+)/iu);
      const id = t.match(/(?:^|[^\d.])(\d+\.\d+\.\d+)(?![\d.])/);
      const uv = t.match(/\bu\s*=\s*(-?\d+)\s*[,; ]+\s*v\s*=\s*(-?\d+)(?![\d.])/i);
      const point = t.match(/\(\s*(-?\d+)\s*,\s*(-?\d+)\s*\)/);
      const paths = parsePath(t);
      const backwards =
        /^(?:iska ulta|is ka ulta|reverse it|reverse that|what were its sources|uske mool swar)[?!. ]*$/i.test(
          t,
        );
      const sameRule =
        /^(?:kaunsa sutra|kaun sa sutra|which rule|which sutra|iska sutra|what rule was that)[?!. ]*$/i.test(
          t,
        );
      if (!t || t.length > 360) topic = null;
      else if (backwards || sameRule) {
        topic = backwards ? "reverse" : "sutra";
        method = "memory";
      } else if (id && (/s[uū]tra|सूत्र/i.test(t) || t === id[1])) {
        topic = "sutra";
        method = "typed";
      } else if (pair) {
        topic = "join";
        method = "typed";
      } else if (uv) {
        topic = "curvature";
        method = "typed";
      } else if (paths) {
        topic = "path";
        method = "typed";
      } else if (point && /\bemk\b|ईएमके/i.test(t)) {
        topic = "emk";
        method = "typed";
      } else if (/^(?:reverse|ulta)\s+[^\s?.!]+\s*[?.!]?$/i.test(t)) {
        topic = "reverse";
        method = "typed";
      } else if (/^s[uū]tra\s+/i.test(t)) {
        topic = "sutra";
        method = "typed";
      }
      const fallback = L(
        "I could not identify a supported calculation or source. Try a sūtra number, a vowel pair or one of the examples.",
        "Is sawaal ke liye koi bharosemand operator ya source nahi mila. Ek sūtra number, vowel pair ya neeche diya example aazmao.",
      );
      if (!topic)
        return {
          topic: null,
          title: L("Outside this model", "Model ki seema"),
          text: fallback,
          detail: "",
          source: null,
          method,
          memory: {},
        };
      const card = cards[topic];
      const out = {
        topic,
        title: card.title,
        text: card[lang] || card.en,
        detail: "",
        source: card.source,
        also: card.also || null,
        evidence: card.evidence,
        method,
        memory: {},
        computed: false,
      };
      if ((backwards && !memory.surface) || (sameRule && !memory.rule)) {
        out.text = L(
          "First join a pair, for example i + u. Then I can use that result for this follow-up.",
          "Pehle i + u jaise do swar jodo. Tab main usi natije ka ulta ya sūtra bata sakta hoon.",
        );
        return out;
      }
      if (topic === "join" && pair) {
        const a = sounds.get(pair[1]),
          b = sounds.get(pair[2]);
        if (!op.sandhi.vowels.includes(a) || !op.sandhi.vowels.includes(b)) {
          out.text = L(
            "This junction model accepts i, ī, u and ū. The supplied pair is outside that alphabet.",
            "Is sandhi model mein i, ī, u, ū chalte hain. Di hui jodi iski seema se bahar hai.",
          );
          return out;
        }
        const r = PaniniLab.forward(op.sandhi, a, b);
        if (!r.agrees) throw Error("Independent join failed.");
        out.text = a + " + " + b + " → " + r.surface + " (" + op.sandhi.scripts[r.surface] + ")";
        out.detail =
          L("Predicted rule ", "Chuna hua niyam ") +
          r.rule +
          " · " +
          index.get(r.rule).sanskrit +
          L(
            ". The 7-qubit join verified the 4-qubit prediction.",
            ". Saat-qubit circuit ne chaar-qubit prediction ki jaanch ki.",
          );
        out.memory = { surface: r.surface, rule: r.rule };
        out.computed = true;
      } else if (topic === "reverse") {
        const tokens = t.match(/[A-Za-zāīūṛṝḷ\u0900-\u097f]+/gu) || [];
        const form = backwards
          ? memory.surface
          : tokens.map((s) => sounds.get(s)).find((k) => Object.hasOwn(op.sandhi.surfaceCodes, k));
        if (!form) return out;
        const r = PaniniLab.reverse(op.sandhi, form);
        if (!r.agrees) throw Error("Independent reverse search failed.");
        const hits = r.candidates.filter((c) => c.match);
        out.text =
          form +
          " (" +
          op.sandhi.scripts[form] +
          ") ← " +
          hits.map((c) => c.left + " + " + c.right).join(" / ");
        out.detail =
          L(
            "One Grover step gives a total valid-pair probability of ",
            "Ek Grover step ke baad sahi pair milne ki kul chance ",
          ) +
          r.exact +
          " (" +
          pct(r.hitMass) +
          ").";
        out.computed = true;
      } else if (topic === "sutra") {
        const number = sameRule ? memory.rule : id?.[1];
        let matches = [];
        if (number) {
          const line = index.get(number);
          if (line) matches = [line];
        } else {
          const word = t.match(/(?:s[uū]tra|सूत्र)\s+([\u0900-\u097f]{2,})/i)?.[1];
          if (!word) return out;
          matches = PaniniLab.findSutras(rows, word);
        }
        if (!matches.length) {
          out.text = L(
            "No matching entry in the pinned witness.",
            "Is pinned pāṭh mein yeh entry nahi mili.",
          );
          return out;
        }
        out.text = matches
          .slice(0, 4)
          .map((row) => row.id + " · " + row.sanskrit)
          .join("\n");
        out.detail =
          L("Matching records: ", "Milte hue records: ") +
          matches.length +
          L(
            ". Electronic witness credited to Nīleśh Bodas / ashtadhyayi.com.",
            ". Electronic pāṭh ka srot Nīleśh Bodas / ashtadhyayi.com.",
          );
        out.source = card.source + "#L" + matches[0].line;
      } else if (topic === "bell") {
        const minus = /\b(?:minus|negative)\b|बेल\s*माइनस|bell\s*[-−]/i.test(t);
        const plus = /\b(?:plus|positive)\b|बेल\s*प्लस|bell\s*\+/i.test(t);
        if (minus && plus) return out;
        const sign = minus ? -1 : 1,
          gates = op.bell[String(sign)],
          r = bellResult(gates);
        if (!near(r.xx, sign) || !near(r.zz, 1) || !near(r.p00 + r.p11, 1))
          throw Error("Bell stabilizer check failed.");
        out.text = "Bell " + (minus ? "−" : "+") + " · P(00) = " + pct(r.p00) + ", P(11) = " + pct(r.p11);
        out.detail =
          gates.map(([g, ...qs]) => g.toUpperCase() + "(" + qs.join(",") + ")").join(" → ") +
          " · ⟨XX⟩ = " +
          (sign === 1 ? "+1" : "−1") +
          ", ⟨ZZ⟩ = +1." +
          (!plus && !minus ? L(" Used the plus state.", " Plus state li gayi hai.") : "");
        out.computed = true;
      } else if (topic === "curvature" && uv) {
        const u = Number(uv[1]),
          v = Number(uv[2]),
          ref = op.curvature.reference[u + "," + v];
        if (!ref) {
          out.text = L(
            "Use nonzero integer u and v in [−7,7].",
            "u aur v −7 se 7 tak ki nonzero poori sankhyayen honi chahiye.",
          );
          return out;
        }
        const p = curvatureProbability(u, v, bundle.curvatureModel);
        const exact = responseFraction(u, v);
        if (!near(p, ref.p) || exact !== ref.curvature) throw Error("Native curvature check failed.");
        out.text = L("Selected response curvature = ", "Is model ki response curvature = ") + exact;
        out.detail =
          L(
            "Four-qubit model probability of a negative sign: ",
            "Chaar-qubit model ke hisaab se negative sign ki chance: ",
          ) +
          pct(p) +
          L(
            ". The exact source gives uv/324 in this finite family.",
            ". Is finite family ka exact source uv/324 deta hai.",
          );
        out.computed = true;
      } else if (topic === "path" && paths) {
        const values = paths.map(pathMemory);
        out.text = paths
          .map(
            (g, i) =>
              g.join(", ") +
              " → " +
              L("endpoint ", "antim point ") +
              values[i].endpoint +
              ", memory " +
              values[i].memory,
          )
          .join("\n");
        out.detail = L(
          "For each new step b, add (previous endpoint × b) to memory. The closed-form sum independently agrees.",
          "Har naye kadam b par pichhla point × b memory mein jodo. Alag closed-form hisaab bhi yahi natija deta hai.",
        );
        out.computed = true;
      } else if (topic === "emk" && point) {
        const x = Number(point[1]),
          y = Number(point[2]);
        if (Math.abs(x) > 100 || Math.abs(y) > 100) {
          out.text = L(
            "Use integer coordinates between −100 and 100.",
            "−100 se 100 tak ke poore coordinates do.",
          );
          return out;
        }
        out.text =
          "R(K(" +
          x +
          "," +
          y +
          ")) = (" +
          -x +
          "," +
          y +
          ")\nK(R(" +
          x +
          "," +
          y +
          ")) = (" +
          x +
          "," +
          -y +
          ")";
        out.detail = L(
          "K swaps the coordinates. R is a counterclockwise quarter turn. In this plane representation RK = −KR.",
          "K dono coordinates badalta hai. R baayen 90° ghumata hai. Is plane mein RK = −KR.",
        );
        out.computed = true;
      }
      return out;
    }
    return { reply, route };
  }
  return { makeRouter, makeAssistant, pathMemory, curvatureProbability, bellResult };
})();
