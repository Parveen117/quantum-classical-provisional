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
      } else result.at(-1).push((model.intentPolicy.aliases || {})[token] ?? token);
    }
    return result;
  }

  function relationalIntentV2(model, text) {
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

  function relationalIntent(model, text) {
    const policy = model.intentPolicy;
    if (policy.schema !== "recognition-relational-intent-v3") return relationalIntentV2(model, text);
    const parts = clauses(text.replace(/°/g, " degrees "), model);
    const patterns = Object.fromEntries(Object.entries(policy.groups).map(([name, terms]) =>
      [name, terms.map((term) => clauses(term, model)[0])]));
    function positions(part, needle) {
      if (!needle.length) return [];
      const found = [];
      for (let i = 0; i + needle.length <= part.length; i++) {
        if (needle.every((token, j) => part[i + j] === token)) found.push(i);
      }
      return found;
    }
    const has = (part, group) => patterns[group].some((needle) => positions(part, needle).length > 0);
    const negators = new Set(policy.negators);
    const hindiNegators = new Set(["nahi", "nahin", "mat", "नहीं", "नही", "मत"]);
    const epistemic = new Set(["know", "sure", "understand", "samajh", "जानता", "पता", "समझ"]);
    const goalGroups = new Set(policy.goalGroups);
    const denial = parts.map((part) => has(part, "denyAction") && !part.some((token) => epistemic.has(token)));
    // An excluded output differs from a statement that empirical evidence is absent.
    const outputTerms = new Set(["answer", "response", "contain", "include", "chahiye", "उत्तर", "चाहिए"]);
    for (const [i, part] of parts.entries()) {
      denial[i] ||= part.includes("no") && part.some((token) => outputTerms.has(token));
    }
    const events = {};
    for (const [group, needles] of Object.entries(patterns)) {
      const values = [];
      for (const [number, part] of parts.entries()) {
        for (const needle of needles) {
          for (const i of positions(part, needle)) {
            const before = part.slice(Math.max(0, i - 4), i), after = part.slice(i + needle.length, i + needle.length + 3);
            let negative = before.some((token) => negators.has(token)) && !before.some((token) => epistemic.has(token));
            negative ||= after.some((token, j) => hindiNegators.has(token) && (j === 0 || !["or", "ya", "या"].includes(after[j - 1])));
            if (goalGroups.has(group)) negative ||= denial[number];
            for (const needleNo of patterns.queryNegation) {
              negative ||= positions(part, needleNo).some((j) => i < j && j < i + needle.length + 9);
              if (number + 1 < parts.length) negative ||= positions(parts[number + 1], needleNo).some((j) => j < 3);
            }
            values.push({clause: number, start: i, end: i + needle.length, negated: Boolean(negative), directive: Boolean(denial[number])});
          }
        }
      }
      events[group] = values;
    }
    const allHits = Object.fromEntries(Object.entries(events).map(([name, values]) => [name, values.length > 0]));
    const active = Object.fromEntries(Object.entries(events).map(([name, values]) => [name, values.some((event) => !event.negated)]));
    const hits = {...allHits, ...Object.fromEntries(policy.activeGroups.map((name) => [name, active[name]]))};
    const operationGroups = new Set(["forwardOperation", "forwardResult", "reverseOperation", "reverseTarget", "reverseQuestion"]);
    for (const group of goalGroups) {
      if (!policy.activeGroups.includes(group) && !operationGroups.has(group))
        hits[group] = events[group].some((event) => !event.negated || !event.directive);
    }
    function result(topic, reason, rules, blocked = false, goals = []) {
      return {topic, blocked, reason, rules: [...new Set(rules)], hits, goals: [...new Set(goals)]};
    }

    const outside = policy.outsideGroups.filter((group) => hits[group]);
    outside.push(...policy.scopeRules.filter((rule) => rule.all.every((group) => hits[group]) &&
      !(rule.none || []).some((group) => hits[group])).map((rule) => rule.id));
    if (hits.solveAction && (hits.calculus || hits.algebra) && /[a-z]\s*(?:\^|\*\*)\s*[a-z0-9]+|[a-z][²³⁴⁵⁶⁷⁸⁹]/.test(text.toLowerCase()))
      outside.push("general-symbolic-solver-unavailable");
    const emkScope = hits.emk || (hits.mirror && hits.turn);
    if (emkScope) {
      // The finite operator is a diagonal reflection and a counterclockwise
      // quarter-turn. Coordinates are never interpreted as rotation angles.
      const clockwise = events.emkClockwise.some((e) => !e.negated && !events.emkCounterclockwise.some((c) =>
        !c.negated && c.clause === e.clause && c.start <= e.start && c.end >= e.end));
      const ninety = new Set(["90", "९०", "ninety", "nabbe", "नब्बे"]);
      const angular = events.angularModification.filter((e) => !e.negated);
      const statedAngles = angular.filter((e) => ["degree", "degrees", "डिग्री"].includes(parts[e.clause][e.start]))
        .map((e) => e.start ? parts[e.clause][e.start - 1] : "");
      // Conceptual quarter-turn questions without executable points can
      // discuss the declared relation; actual executions remain stricter.
      const conceptualAngle = !(hits.solveAction || hits.symbolicExecution || hits.predictionGoal) &&
        !/[\[(]|\b[xy]\b|एक्स|वाई/u.test(text.toLowerCase());
      const supportedAngle = statedAngles.length > 0 && statedAngles.every((a) => ninety.has(a)) && (hits.emkCounterclockwise || conceptualAngle);
      const angleNamesValid = angular.every((e) => !["angle", "angles", "कोण"].includes(parts[e.clause][e.start]) ||
        parts[e.clause].slice(Math.max(0, e.start - 2), e.end + 2).some((t) => ninety.has(t) || t === "quarter"));
      if (angular.length && (supportedAngle || hits.emkQuarterTurn) && !(hits.bell || hits.quantumPair)) {
        // Naming the default must not hide a different stated angle.
        if (angleNamesValid && statedAngles.every((a) => ninety.has(a)) && !angular.some((e) => parts[e.clause][e.start] === "tilted")) {
          const i = outside.indexOf("angularModification");
          if (i !== -1) outside.splice(i, 1);
        }
      }
      let modifiedTurn = false;
      for (const e of events.turn) {
        if (e.negated) continue;
        const tail = parts[e.clause].slice(e.end, e.end + 3);
        if (tail.length && ["by", "through"].includes(tail[0])) {
          const valid = tail.length >= 2 && (tail[1] === "quarter" ||
            (ninety.has(tail[1]) && (hits.emkCounterclockwise || hits.emkQuarterTurn)) ||
            (tail.length >= 3 && ["a", "one"].includes(tail[1]) && tail[2] === "quarter"));
          modifiedTurn ||= !valid;
        }
      }
      if (clockwise || hits.emkNonQuarterTurn || modifiedTurn) outside.push("unsupported-emk-turn");
    }
    if (outside.length) return result(null, "unsupported_scope", outside, true);

    // Accumulate all requested goals before a precedence rule chooses a capability.
    const matched = [];
    for (const rule of policy.rules) {
      const globally = rule.all.every((group) => hits[group]) && !(rule.none || []).some((group) => hits[group]);
      const locally = parts.some((_, i) => rule.all.every((group) => events[group].some((event) =>
        event.clause === i && !event.negated)) && !(rule.none || []).some((group) => events[group].some((event) =>
        event.clause === i && !event.negated)));
      if (globally || locally) matched.push(rule);
    }
    let topics = [...new Set(matched.map((rule) => rule.topic))];
    const rules = matched.map((rule) => rule.id);
    const sandhi = hits.sandhiCore || (hits.sandhi && !(hits.sutra || hits.textLookup)) ||
      (hits.sound && hits.forwardOperation) || (hits.pair && hits.reverseTarget);
    if (sandhi) {
      const lookup = hits.sutra && hits.textLookup;
      const reverseSet = hits.pair && hits.candidateSet && (hits.reverseTarget || !hits.forwardOperation);
      const queryEvents = events.reverseQuestion.filter((event) => !event.negated);
      if (reverseSet && hits.seek) queryEvents.push(...events.reverseTarget.filter((event) => !event.negated));
      const coordinators = new Set(["and", "or", "aur", "ya", "और", "या"]);
      const forward = events.forwardOperation.some((event) => !event.negated && !queryEvents.some((q) =>
        q.clause === event.clause && q.end <= event.start &&
        !parts[q.clause].slice(q.end, event.start).some((token) => coordinators.has(token))));
      const reverse = hits.reverseOperation || hits.reverseQuestion || reverseSet || (hits.reverseTarget && !forward && !lookup);
      const requestedResult = events.forwardResult.some((event) => !event.negated && events.seek.some((seek) =>
        seek.clause === event.clause && !seek.negated && event.start - seek.end >= 0 && event.start - seek.end <= 4));
      const positiveForwardResult = hits.forwardResult && !lookup && (!reverse || requestedResult);
      if (forward || positiveForwardResult) { topics.push("join"); rules.push("sandhi-pair-to-surface"); }
      if (reverse) { topics.push("reverse"); rules.push("sandhi-surface-to-pairs"); }
      if (!(forward || positiveForwardResult || reverse || lookup))
        return result(null, "ambiguous_intent", ["sandhi-direction-missing"], true);
    }

    topics = [...new Set(topics)];
    // Contextual source references differ from separately requested outputs.
    const sourceTopics = new Set(["algebra", "calculus", "recognition"]);
    if (topics.some((topic) => !sourceTopics.has(topic))) {
      function contextual(event) {
        if (event.negated) return true;
        const part = parts[event.clause];
        const anchors = events.morphic.filter((m) => m.clause === event.clause && !m.negated &&
          event.start - m.end >= 0 && event.start - m.end <= 2);
        return anchors.some((m) => part.slice(Math.max(0, m.start - 3), m.start).some((t) => ["in", "within", "from"].includes(t)) ||
          part.slice(event.end, event.end + 2).some((t) => ["mein", "me", "में"].includes(t)));
      }
      const contextualTopics = new Set(topics.filter((topic) => sourceTopics.has(topic) &&
        policy.topicGoals[topic].every((g) => events[g].every(contextual))));
      topics = topics.filter((topic) => !contextualTopics.has(topic));
      if (contextualTopics.size) {
        const matchedIds = new Set(matched.map((r) => r.id));
        const retainedRules = [...matched.filter((r) => !contextualTopics.has(r.topic)).map((r) => r.id),
          ...rules.filter((r) => !matchedIds.has(r))];
        rules.splice(0, rules.length, ...retainedRules);
      }
    }
    const uncertain = hits.uncertainGoal, alternatives = hits.alternative;
    if (uncertain && (sandhi || topics.length))
      return result(null, "ambiguous_intent", ["unresolved-requested-goal"], true, topics);
    if (sandhi && alternatives && allHits.inputRole && allHits.outputRole)
      return result(null, "ambiguous_intent", ["sandhi-input-output-role-choice"], true, topics);
    if (topics.length > 1)
      return result(null, "ambiguous_intent", ["competing-requested-goals", ...rules], true, topics);
    const sourceOnly = hits.morphic && (hits.calculus || hits.algebra || hits.recognition);
    if (sourceOnly && (!topics.length || sourceTopics.has(topics[0]))) {
      const methodExplanation = hits.sourceDefinition && hits.methodQuestion && events.symbolicExecution.filter((e) => !e.negated)
        .every((e) => events.methodQuestion.some((m) => !m.negated && m.clause === e.clause && m.end <= e.start));
      if (hits.predictionGoal || (hits.symbolicExecution && !methodExplanation))
        return result(null, "unsupported_scope", ["source-explanation-cannot-supply-external-result"], true, topics);
    }
    for (const topic of topics) {
      for (const group of policy.topicGoals[topic]) {
        const positive = events[group].some((event) => !event.negated);
        const negative = events[group].some((event) => event.negated && event.directive);
        if (positive && negative)
          return result(null, "ambiguous_intent", ["requested-and-excluded-" + topic], true, topics);
      }
      if (topic === "emk" && hits.exclusiveChoice && !hits.comparison && events.mirror.length > 1 && events.turn.length > 1)
        return result(null, "ambiguous_intent", ["competing-operation-orders"], true, topics);
    }
    if (sandhi) {
      const selected = topics[0] || null, groups = policy.topicGoals[selected] || [];
      if (["join", "reverse"].includes(selected) && groups.some((group) => events[group].some((event) => event.negated && event.directive)))
        return result(null, "ambiguous_intent", ["sandhi-requested-direction-excluded"], true, topics);
    }
    if (!topics.length && denial.some(Boolean)) return result(null, "excluded_intent", ["no-positive-requested-goal"], true);
    return result(topics[0] || null, topics.length ? "relational_scope" : "statistical_proposal", rules, false, topics);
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
