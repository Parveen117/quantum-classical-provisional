/* Shared data policy; keep parity with router.py. No evaluation data is loaded. */
const RecognitionRouting = (() => {
  "use strict";
  function clauses(text, model) {
    const folded = Array.from(text.normalize("NFC").toLowerCase(), (c) => model.normalize[c] || c)
      .join("").replace(/[’‘]/g, "'").replace(/[,;.!?।]+/g, " | ");
    const tokens = folded.match(/[a-z0-9'\u0900-\u0963\u0966-\u097f]+|\|/g) || [];
    const result = [[]];
    for (const token of tokens) {
      if (token === "|" || model.intentPolicy.contrast.includes(token)) {
        if (result.at(-1).length) result.push([]);
      } else result.at(-1).push(token);
    }
    return result;
  }

  function relationalIntent(model, text) {
    const policy = model.intentPolicy, parts = clauses(text, model);
    const hindiNegators = new Set(["nahi", "nahin", "mat", "नहीं", "नही", "मत"]);
    const uncertainty = new Set(["know", "sure", "understand", "samajh", "जानता", "पता"]);
    function occurrences(phrase) {
      const needle = clauses(phrase, model)[0];
      if (!needle.length) return [];
      const result = [];
      for (const [number, part] of parts.entries()) {
        for (let i = 0; i + needle.length <= part.length; i++) {
          if (!needle.every((token, j) => token === part[i + j])) continue;
          const before = part.slice(Math.max(0, i - 4), i), after = part.slice(i + needle.length, i + needle.length + 3);
          let negated = (before.some((t) => policy.negators.includes(t)) && !before.some((t) => uncertainty.has(t))) ||
            after.some((t, j) => hindiNegators.has(t) && (j === 0 || !["or", "ya", "या"].includes(after[j - 1])));
          for (const disclaimer of policy.groups.queryNegation) {
            const tail = clauses(disclaimer, model)[0];
            for (let j = i + needle.length; j < Math.min(part.length, i + needle.length + 9); j++) {
              if (tail.every((t, k) => part[j + k] === t)) negated = true;
            }
            if (number + 1 < parts.length) {
              const following = parts[number + 1];
              for (let j = 0; j < Math.min(3, following.length); j++) {
                if (tail.every((t, k) => following[j + k] === t)) negated = true;
              }
            }
          }
          result.push({ clause: number, start: i, end: i + needle.length, negated });
        }
      }
      return result;
    }
    const events = Object.fromEntries(Object.entries(policy.groups).map(([key, terms]) => [key, terms.flatMap(occurrences)]));
    const hits = Object.fromEntries(Object.entries(events).map(([key, values]) => [key, values.length > 0]));
    for (const group of policy.activeGroups) hits[group] = events[group].some((event) => !event.negated);
    const outside = policy.outsideGroups.filter((group) => hits[group]);
    outside.push(...policy.scopeRules.filter((rule) => rule.all.every((g) => hits[g])).map((rule) => rule.id));
    if (hits.solveAction && (hits.calculus || hits.algebra) && /[a-z]\s*(?:\^|\*\*)\s*[a-z0-9]+|[a-z][²³⁴⁵⁶⁷⁸⁹]/.test(text.toLowerCase()))
      outside.push("general-symbolic-solver-unavailable");
    if (outside.length) return { topic: null, blocked: true, reason: "unsupported_scope", rules: outside, hits };
    const sandhi = hits.sandhi || (hits.sound && hits.forwardOperation) || (hits.pair && hits.reverseTarget);
    if (sandhi) {
      const reverseSet = hits.pair && hits.candidateSet && (hits.reverseTarget || !hits.forwardOperation);
      const queryEvents = events.reverseQuestion.filter((event) => !event.negated);
      if (reverseSet && hits.seek) queryEvents.push(...events.reverseTarget.filter((event) => !event.negated));
      const coordinators = new Set(["and", "or", "aur", "ya", "और", "या"]);
      const forwardEvents = events.forwardOperation.filter((event) => !event.negated && !queryEvents.some((q) =>
        q.clause === event.clause && q.end <= event.start &&
        !parts[q.clause].slice(q.end, event.start).some((t) => coordinators.has(t))));
      const forward = forwardEvents.length > 0;
      const reverse = hits.reverseOperation || hits.reverseQuestion || reverseSet || (hits.reverseTarget && !forward);
      const deniedForward = events.forwardOperation.some((event) => event.negated);
      const deniedReverse = ["reverseOperation", "reverseTarget", "reverseQuestion"].some((g) => events[g].some((event) => event.negated));
      if ((forward && reverse) || (forward && deniedForward) || (reverse && deniedReverse))
        return { topic: null, blocked: true, reason: "ambiguous_intent", rules: ["sandhi-direction-conflict"], hits };
      if (reverse)
        return { topic: "reverse", blocked: false, reason: "antecedents_requested", rules: ["sandhi-surface-to-pairs"], hits };
      if (forward || hits.forwardResult)
        return { topic: "join", blocked: false, reason: "surface_requested", rules: ["sandhi-pair-to-surface"], hits };
      if (!(hits.textLookup || hits.sutra))
        return { topic: null, blocked: true, reason: "ambiguous_intent", rules: ["sandhi-direction-missing"], hits };
    }
    const matched = policy.rules.filter((rule) => rule.all.every((g) => hits[g]) && !(rule.none || []).some((g) => hits[g]));
    const topics = [...new Set(matched.map((r) => r.topic))], rules = matched.map((r) => r.id);
    if (topics.length > 1) return { topic: null, blocked: true, reason: "ambiguous_intent", rules, hits };
    return { topic: topics[0] || null, blocked: false, reason: topics.length ? "relational_scope" : "statistical_proposal", rules, hits };
  }

  function applyIntent(model, text, raw, candidate, fraction) {
    if (!model.intentPolicy) return raw;
    const intent = relationalIntent(model, text);
    let topic = intent.blocked ? null : (intent.topic || raw.topic), reason = intent.reason;
    if (topic && !model.intentPolicy.support[topic].some((groups) => groups.every((g) => intent.hits[g]))) {
      topic = null; reason = "unsupported_scope";
    }
    const decisionMethod = topic === raw.topic && !intent.blocked ? "learned" : (topic ? "intent" : "scope");
    return { ...raw, topic, candidateTopic: candidate, knownFraction: Number(fraction.toFixed(6)), decisionMethod,
      reason, intent: { topic: intent.topic, rules: intent.rules } };
  }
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
      return applyIntent(model, text, { topic: accepted ? model.topics[idx] : null, score, margin }, model.topics[idx], known / Math.max(1, words.length));
    };
  }

  return { makeRouter };
})();
