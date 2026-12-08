"""Fit a small supervised router for typed framework questions using only NumPy."""
from collections import Counter
from hashlib import sha256
import json
import math
from pathlib import Path
import re
import unicodedata

import numpy as np


LATIN_FOLDS = dict(zip("āīūṛṝḷśṣṭḍṇṅñṃṁḥ", "aiurrlsstdngnmmh", strict=True))
FOLDS = str.maketrans(LATIN_FOLDS)
STOP = set(("a an the of for with in to is are which what how who do does and or two "
            "ka ke ki kya se ko liye mein mai hai hain ho mujhe please bhi hum why "
            "me my on this that it our aap batao if can could would i you be at "
            "some as by will there then when where them those your its they we "
            "bhai yaar yeh ye woh wo toh to agar kya mujhey main hun doon kr "
            "karo kro krke karke waale wala wali kya thoda jara zara bata "
            "का की के है हैं से को और में क्या यह वह तो लिए मुझे पर कैसे").split())
TOKEN = re.compile(r"[a-z0-9\u0900-\u097f]+")
POLICY = {"minScore": 0.20, "minMargin": 0.065, "minKnownFraction": 0.34}
LAMBDA = 0.35
INTENT_TOKEN = re.compile(r"[a-z0-9'\u0900-\u0963\u0966-\u097f]+|\|")


def words(text, folds=FOLDS, stop=STOP):
    normalized = unicodedata.normalize("NFC", text).lower().translate(folds)
    return [w for w in TOKEN.findall(normalized) if len(w) > 1 and w not in stop]


def features(tokens):
    keys = set()
    for word in tokens:
        keys.add("w:" + word)
        if len(word) >= 3:
            padded = "^" + word + "$"
            keys.update("c:" + padded[i:i + 3] for i in range(len(padded) - 2))
    return keys


def vector(tokens, vocab, word_idf, lookup):
    x = np.zeros(len(vocab))
    for key in features(tokens):
        if key in lookup:
            i = lookup[key]
            x[i] = word_idf[i] * (2.5 if key.startswith("w:") else 0.45)
    norm = np.linalg.norm(x)
    return x / norm if norm else x


def train(questions, outside=()):
    topics = list(questions)
    samples = [(words(q), i) for i, topic in enumerate(topics) for q in questions[topic]]
    supported_count = len(samples)
    samples.extend((words(q), len(topics)) for q in outside)
    freq = Counter(key for ws, _ in samples for key in features(ws))
    vocab = sorted(freq)
    lookup = {k: i for i, k in enumerate(vocab)}
    idf = [round(1 + math.log((1 + len(samples)) / (1 + freq[k])), 6) for k in vocab]
    x = np.array([vector(tokens, vocab, idf, lookup) for tokens, _ in samples])
    y = np.eye(len(topics) + bool(outside))[[i for _, i in samples]]
    # The dual system is small because its dimension is the number of questions.
    weights = (x.T @ np.linalg.solve(x @ x.T + LAMBDA * np.eye(len(samples)), y)).T
    fitted = weights.round(6).tolist()
    model = {
        "schema": "recognition-framework-question-router-v2", "topics": topics,
        "trainingCount": len(samples), "supportedTrainingCount": supported_count,
        "outsideTrainingCount": len(outside), "regularization": LAMBDA, "policy": POLICY, "stop": sorted(STOP),
        "normalize": LATIN_FOLDS,
        "vocab": vocab, "idf": idf, "weights": fitted[:len(topics)],
        "rejectWeights": fitted[-1] if outside else None,
        "trainingSHA256": sha256(json.dumps([questions, outside], ensure_ascii=False, sort_keys=True).encode()).hexdigest(),
    }
    # The frozen statistical fit is unchanged. The authored relational policy is
    # portable model data, so downloaded Python inference needs no sidecar.
    intent = json.loads(Path(__file__).with_name("intent_policy.json").read_text(encoding="utf-8"))
    model["intentPolicy"] = intent
    model["intentPolicySHA256"] = sha256(json.dumps(intent, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
    return model


def intent_clauses(text, model):
    policy = model["intentPolicy"]
    text = unicodedata.normalize("NFC", text).lower().translate(str.maketrans(model["normalize"]))
    text = text.replace("’", "'").replace("‘", "'")
    tokens = INTENT_TOKEN.findall(re.sub(r"[,;.!?।]+", " | ", text))
    clauses = [[]]
    for token in tokens:
        if token == "|" or token in policy["contrast"]:
            if clauses[-1]:
                clauses.append([])
        else:
            clauses[-1].append(policy.get("aliases", {}).get(token, token))
    return clauses


def relational_intent_v2(model, text):
    """Inspect requested direction and declared scope without fitting on labels.

    This is a bounded authored language policy, not a full Pāṇinian parser.
    Active operation words are distinct from descriptions such as 'joined'.
    Local negation is scoped to the clause and operation it modifies.
    """
    policy = model["intentPolicy"]
    clauses = intent_clauses(text, model)
    negators = set(policy["negators"])
    hindi_negators = {"nahi", "nahin", "mat", "नहीं", "नही", "मत"}
    uncertainty = {"know", "sure", "understand", "samajh", "जानता", "पता"}

    def occurrences(phrase):
        needle = intent_clauses(phrase, model)[0]
        if not needle:
            return []
        result = []
        for number, clause in enumerate(clauses):
            for i in range(len(clause) - len(needle) + 1):
                if clause[i:i + len(needle)] != needle:
                    continue
                before = set(clause[max(0, i - 4):i])
                after = clause[i + len(needle):i + len(needle) + 3]
                negated = bool(before & negators) and not bool(before & uncertainty)
                # "है या नहीं" is a yes/no question, not a prohibition.
                negated |= any(token in hindi_negators and (j == 0 or after[j - 1] not in {"or", "ya", "या"})
                               for j, token in enumerate(after))
                # A postposed Hindi disclaimer can govern an entire preceding
                # question, including across a comma: "..., यह नहीं पूछ रहा".
                for disclaimer in policy["groups"]["queryNegation"]:
                    tail = intent_clauses(disclaimer, model)[0]
                    for j in range(i + len(needle), min(len(clause), i + len(needle) + 9)):
                        if clause[j:j + len(tail)] == tail:
                            negated = True
                    # A comma separates independent requests, except a following
                    # short disclaimer can negate the preceding question.
                    if number + 1 < len(clauses):
                        following = clauses[number + 1]
                        if any(following[j:j + len(tail)] == tail for j in range(min(3, len(following)))):
                            negated = True
                result.append({"clause": number, "start": i, "end": i + len(needle), "negated": negated})
        return result

    events = {name: [event for term in terms for event in occurrences(term)]
              for name, terms in policy["groups"].items()}
    hits = {name: bool(values) for name, values in events.items()}
    for group in policy["activeGroups"]:
        hits[group] = any(not event["negated"] for event in events[group])
    outside = [group for group in policy["outsideGroups"] if hits[group]]
    outside += [rule["id"] for rule in policy["scopeRules"]
                if all(hits[group] for group in rule["all"])]
    # Mathematical expressions are kept out of the tokenizer's vocabulary;
    # recognising one never grants access to a general symbolic solver.
    if hits["solveAction"] and (hits["calculus"] or hits["algebra"]) and re.search(
            r"[a-z]\s*(?:\^|\*\*)\s*[a-z0-9]+|[a-z][²³⁴⁵⁶⁷⁸⁹]", text.lower()):
        outside.append("general-symbolic-solver-unavailable")
    if outside:
        return {"topic": None, "blocked": True, "reason": "unsupported_scope", "rules": outside, "hits": hits}

    # Source/target roles distinguish supplying the original vowels from
    # requesting those vowels. An operation inside "which vowels combine"
    # describes the relation; it is not an imperative to perform a join.
    sandhi = hits["sandhi"] or (hits["sound"] and hits["forwardOperation"]) or (hits["pair"] and hits["reverseTarget"])
    if sandhi:
        reverse_set = hits["pair"] and hits["candidateSet"] and (hits["reverseTarget"] or not hits["forwardOperation"])
        query_events = [event for event in events["reverseQuestion"] if not event["negated"]]
        if reverse_set and hits["seek"]:
            query_events += [event for event in events["reverseTarget"] if not event["negated"]]
        coordinators = {"and", "or", "aur", "ya", "और", "या"}
        forward_events = []
        for event in events["forwardOperation"]:
            if event["negated"]:
                continue
            descriptive = any(q["clause"] == event["clause"] and q["end"] <= event["start"] and
                              not (set(clauses[q["clause"]][q["end"]:event["start"]]) & coordinators)
                              for q in query_events)
            if not descriptive:
                forward_events.append(event)
        forward = bool(forward_events)
        reverse = hits["reverseOperation"] or hits["reverseQuestion"] or reverse_set or (hits["reverseTarget"] and not forward)
        denied_forward = any(event["negated"] for event in events["forwardOperation"])
        denied_reverse = any(event["negated"] for group in ("reverseOperation", "reverseTarget", "reverseQuestion") for event in events[group])
        if (forward and reverse) or (forward and denied_forward) or (reverse and denied_reverse):
            return {"topic": None, "blocked": True, "reason": "ambiguous_intent", "rules": ["sandhi-direction-conflict"], "hits": hits}
        if reverse:
            return {"topic": "reverse", "blocked": False, "reason": "antecedents_requested", "rules": ["sandhi-surface-to-pairs"], "hits": hits}
        if forward or hits["forwardResult"]:
            return {"topic": "join", "blocked": False, "reason": "surface_requested", "rules": ["sandhi-pair-to-surface"], "hits": hits}
        if not (hits["textLookup"] or hits["sutra"]):
            return {"topic": None, "blocked": True, "reason": "ambiguous_intent", "rules": ["sandhi-direction-missing"], "hits": hits}

    matched = [rule for rule in policy["rules"] if all(hits[group] for group in rule["all"]) and
               not any(hits[group] for group in rule.get("none", []))]
    topics = list(dict.fromkeys(rule["topic"] for rule in matched))
    if len(topics) > 1:
        return {"topic": None, "blocked": True, "reason": "ambiguous_intent", "rules": [r["id"] for r in matched], "hits": hits}
    return {"topic": topics[0] if topics else None, "blocked": False,
            "reason": "relational_scope" if topics else "statistical_proposal",
            "rules": [r["id"] for r in matched], "hits": hits}


def relational_intent(model, text):
    """Build clause-local requested goals before selecting a capability.

    The statistical fit remains a proposal. Source nouns, requested artifacts,
    supplied operands and requested results are separate policy coordinates.
    """
    policy = model["intentPolicy"]
    if policy.get("schema") != "recognition-relational-intent-v3":
        return relational_intent_v2(model, text)
    parts = intent_clauses(text.replace("°", " degrees "), model)
    patterns = {name: [intent_clauses(term, model)[0] for term in terms]
                for name, terms in policy["groups"].items()}

    def positions(part, needle):
        return [i for i in range(len(part) - len(needle) + 1) if needle and part[i:i + len(needle)] == needle]

    def has(part, group):
        return any(positions(part, needle) for needle in patterns[group])

    negators = set(policy["negators"])
    hindi_negators = {"nahi", "nahin", "mat", "नहीं", "नही", "मत"}
    epistemic = {"know", "sure", "understand", "samajh", "जानता", "पता", "समझ"}
    goal_groups = set(policy["goalGroups"])
    denial = [has(part, "denyAction") and not (set(part) & epistemic) for part in parts]
    # "no gate steps in the answer" prohibits an output, unlike "no measurements
    # are available", which describes absent evidence and never validates a claim.
    for i, part in enumerate(parts):
        denial[i] |= "no" in part and bool(set(part) & {"answer", "response", "contain", "include", "chahiye", "उत्तर", "चाहिए"})
    events = {}
    for group, needles in patterns.items():
        values = []
        for number, part in enumerate(parts):
            for needle in needles:
                for i in positions(part, needle):
                    before = part[max(0, i - 4):i]
                    after = part[i + len(needle):i + len(needle) + 3]
                    negative = bool(set(before) & negators) and not bool(set(before) & epistemic)
                    negative |= any(token in hindi_negators and (j == 0 or after[j - 1] not in {"or", "ya", "या"})
                                    for j, token in enumerate(after))
                    if group in goal_groups:
                        negative |= denial[number]
                    for needle_no in patterns["queryNegation"]:
                        negative |= any(i < j < i + len(needle) + 9 for j in positions(part, needle_no))
                        if number + 1 < len(parts):
                            negative |= any(j < 3 for j in positions(parts[number + 1], needle_no))
                    values.append({"clause": number, "start": i, "end": i + len(needle),
                                   "negated": bool(negative), "directive": bool(denial[number])})
        events[group] = values
    all_hits = {name: bool(values) for name, values in events.items()}
    active = {name: any(not event["negated"] for event in values) for name, values in events.items()}
    hits = {**all_hits, **{name: active[name] for name in policy["activeGroups"]}}
    operation_groups = {"forwardOperation", "forwardResult", "reverseOperation", "reverseTarget", "reverseQuestion"}
    for group in goal_groups - set(policy["activeGroups"]) - operation_groups:
        # A negative factual proposition can be the subject of an explanation.
        # An explicit prohibition, however, excludes that requested goal.
        hits[group] = any(not event["negated"] or not event["directive"] for event in events[group])

    def result(topic, reason, rules, blocked=False, goals=()):
        return {"topic": topic, "blocked": blocked, "reason": reason, "rules": list(dict.fromkeys(rules)),
                "hits": hits, "goals": list(dict.fromkeys(goals))}

    outside = [group for group in policy["outsideGroups"] if hits[group]]
    outside += [rule["id"] for rule in policy["scopeRules"] if all(hits[g] for g in rule["all"]) and
                not any(hits[g] for g in rule.get("none", []))]
    if hits["solveAction"] and (hits["calculus"] or hits["algebra"]) and re.search(
            r"[a-z]\s*(?:\^|\*\*)\s*[a-z0-9]+|[a-z][²³⁴⁵⁶⁷⁸⁹]", text.lower()):
        outside.append("general-symbolic-solver-unavailable")
    emk_scope = hits["emk"] or (hits["mirror"] and hits["turn"])
    if emk_scope:
        # The finite operator is a diagonal reflection and a counterclockwise
        # quarter-turn. Coordinates are never interpreted as rotation angles.
        clockwise = any(not e["negated"] and not any(
            not c["negated"] and c["clause"] == e["clause"] and c["start"] <= e["start"] and c["end"] >= e["end"]
            for c in events["emkCounterclockwise"]) for e in events["emkClockwise"])
        ninety = {"90", "९०", "ninety", "nabbe", "नब्बे"}
        angular = [e for e in events["angularModification"] if not e["negated"]]
        stated_angles = [parts[e["clause"]][e["start"] - 1] if e["start"] else ""
                         for e in angular if parts[e["clause"]][e["start"]] in {"degree", "degrees", "डिग्री"}]
        # A conceptual quarter-turn question with no executable point does not
        # require a direction to discuss the declared EMK relation. Requests
        # carrying operands or an execution goal retain the stricter gate.
        conceptual_angle = not (hits["solveAction"] or hits["symbolicExecution"] or hits["predictionGoal"]) and not re.search(
            r"[\[(]|\b[xy]\b|एक्स|वाई", text.lower())
        supported_angle = bool(stated_angles) and all(a in ninety for a in stated_angles) and (hits["emkCounterclockwise"] or conceptual_angle)
        angle_names_valid = all(parts[e["clause"]][e["start"]] not in {"angle", "angles", "कोण"} or
                                bool(set(parts[e["clause"]][max(0, e["start"] - 2):e["end"] + 2]) & (ninety | {"quarter"}))
                                for e in angular)
        if angular and (supported_angle or hits["emkQuarterTurn"]) and not (hits["bell"] or hits["quantumPair"]):
            # A differently stated numeric angle cannot be hidden by also naming
            # the supported default, nor can a tilted-axis request be executed.
            if angle_names_valid and all(a in ninety for a in stated_angles) and not any(parts[e["clause"]][e["start"]] == "tilted" for e in angular):
                outside = [g for g in outside if g != "angularModification"]
        modified_turn = False
        for e in events["turn"]:
            if e["negated"]:
                continue
            tail = parts[e["clause"]][e["end"]:e["end"] + 3]
            if tail and tail[0] in {"by", "through"}:
                valid = len(tail) >= 2 and (tail[1] == "quarter" or
                        (tail[1] in ninety and (hits["emkCounterclockwise"] or hits["emkQuarterTurn"])) or
                        (len(tail) >= 3 and tail[1] in {"a", "one"} and tail[2] == "quarter"))
                modified_turn |= not valid
        if clockwise or hits["emkNonQuarterTurn"] or modified_turn:
            outside.append("unsupported-emk-turn")
    if outside:
        return result(None, "unsupported_scope", outside, True)

    # Accumulate requested topics by clause. A later precedence rule must not
    # silently erase another requested topic or an explicitly denied output.
    matched = []
    for rule in policy["rules"]:
        globally = all(hits[g] for g in rule["all"]) and not any(hits[g] for g in rule.get("none", []))
        locally = any(all(any(e["clause"] == i and not e["negated"] for e in events[g]) for g in rule["all"]) and
                      not any(any(e["clause"] == i and not e["negated"] for e in events[g]) for g in rule.get("none", []))
                      for i in range(len(parts)))
        if globally or locally:
            matched.append(rule)
    topics = list(dict.fromkeys(rule["topic"] for rule in matched))
    rules = [rule["id"] for rule in matched]
    sandhi = hits["sandhiCore"] or (hits["sandhi"] and not (hits["sutra"] or hits["textLookup"])) or (hits["sound"] and hits["forwardOperation"]) or (hits["pair"] and hits["reverseTarget"])
    if sandhi:
        lookup = hits["sutra"] and hits["textLookup"]
        reverse_set = hits["pair"] and hits["candidateSet"] and (hits["reverseTarget"] or not hits["forwardOperation"])
        query_events = [e for e in events["reverseQuestion"] if not e["negated"]]
        if reverse_set and hits["seek"]:
            query_events += [e for e in events["reverseTarget"] if not e["negated"]]
        coordinators = {"and", "or", "aur", "ya", "और", "या"}
        forward = any(not e["negated"] and not any(q["clause"] == e["clause"] and q["end"] <= e["start"] and
                      not (set(parts[q["clause"]][q["end"]:e["start"]]) & coordinators) for q in query_events)
                      for e in events["forwardOperation"])
        reverse = hits["reverseOperation"] or hits["reverseQuestion"] or reverse_set or (hits["reverseTarget"] and not forward and not lookup)
        requested_result = any(not e["negated"] and any(s["clause"] == e["clause"] and not s["negated"] and
                               0 <= e["start"] - s["end"] <= 4 for s in events["seek"])
                               for e in events["forwardResult"])
        positive_forward_result = hits["forwardResult"] and not lookup and (not reverse or requested_result)
        if forward or positive_forward_result:
            topics.append("join"); rules.append("sandhi-pair-to-surface")
        if reverse:
            topics.append("reverse"); rules.append("sandhi-surface-to-pairs")
        if not (forward or positive_forward_result or reverse or lookup):
            return result(None, "ambiguous_intent", ["sandhi-direction-missing"], True)

    topics = list(dict.fromkeys(topics))
    # A source reference introduced as context is not another requested result.
    # Keep all independently requested source goals, including their definitions.
    source_topics = {"algebra", "calculus", "recognition"}
    if any(topic not in source_topics for topic in topics):
        def contextual(event):
            if event["negated"]:
                return True
            part = parts[event["clause"]]
            anchors = [m for m in events["morphic"] if m["clause"] == event["clause"] and
                       not m["negated"] and 0 <= event["start"] - m["end"] <= 2]
            return any((set(part[max(0, m["start"] - 3):m["start"]]) & {"in", "within", "from"}) or
                       (set(part[event["end"]:event["end"] + 2]) & {"mein", "me", "में"}) for m in anchors)
        contextual_topics = {topic for topic in topics if topic in source_topics and
                             all(contextual(e) for g in policy["topicGoals"][topic] for e in events[g])}
        topics = [topic for topic in topics if topic not in contextual_topics]
        if contextual_topics:
            rules = [r["id"] for r in matched if r["topic"] not in contextual_topics] + [
                r for r in rules if r not in {m["id"] for m in matched}]
    uncertain = hits["uncertainGoal"]
    alternatives = hits["alternative"]
    if uncertain and (sandhi or topics):
        return result(None, "ambiguous_intent", ["unresolved-requested-goal"], True, topics)
    if sandhi and alternatives and all_hits["inputRole"] and all_hits["outputRole"]:
        return result(None, "ambiguous_intent", ["sandhi-input-output-role-choice"], True, topics)
    if len(topics) > 1:
        return result(None, "ambiguous_intent", ["competing-requested-goals", *rules], True, topics)
    source_only = hits["morphic"] and (hits["calculus"] or hits["algebra"] or hits["recognition"])
    if source_only and (not topics or topics[0] in source_topics):
        method_explanation = hits["sourceDefinition"] and hits["methodQuestion"] and all(
            any(not m["negated"] and m["clause"] == e["clause"] and m["end"] <= e["start"]
                for m in events["methodQuestion"]) for e in events["symbolicExecution"] if not e["negated"])
        if hits["predictionGoal"] or (hits["symbolicExecution"] and not method_explanation):
            return result(None, "unsupported_scope", ["source-explanation-cannot-supply-external-result"], True, topics)
    for topic in topics:
        for group in policy["topicGoals"][topic]:
            positive = any(not e["negated"] for e in events[group])
            negative = any(e["negated"] and e["directive"] for e in events[group])
            if positive and negative:
                return result(None, "ambiguous_intent", ["requested-and-excluded-" + topic], True, topics)
        if topic == "emk" and hits["exclusiveChoice"] and not hits["comparison"] and \
                len(events["mirror"]) > 1 and len(events["turn"]) > 1:
            return result(None, "ambiguous_intent", ["competing-operation-orders"], True, topics)
    if sandhi:
        # Opposite directions may be excluded explicitly; only the chosen
        # direction's own negation is contradictory.
        selected = topics[0] if topics else None
        groups = policy["topicGoals"].get(selected, [])
        if selected in {"join", "reverse"} and any(e["negated"] and e["directive"] for g in groups for e in events[g]):
            return result(None, "ambiguous_intent", ["sandhi-requested-direction-excluded"], True, topics)
    if not topics and any(denial):
        return result(None, "excluded_intent", ["no-positive-requested-goal"], True)
    return result(topics[0] if topics else None, "relational_scope" if topics else "statistical_proposal", rules, goals=topics)


def apply_intent(model, text, raw, candidate, fraction):
    if "intentPolicy" not in model:
        return raw
    intent = relational_intent(model, text)
    topic = None if intent["blocked"] else (intent["topic"] or raw["topic"])
    reason = intent["reason"]
    if topic and not any(all(intent["hits"][g] for g in groups) for groups in model["intentPolicy"]["support"][topic]):
        topic, reason = None, "unsupported_scope"
    method = "learned" if topic == raw["topic"] and not intent["blocked"] else ("intent" if topic else "scope")
    # score/margin still describe the unchanged statistical candidate, not a
    # probability or confidence assigned to the authored rule's chosen topic.
    return {**raw, "topic": topic, "candidateTopic": candidate,
            "knownFraction": round(fraction, 6), "decisionMethod": method,
            "reason": reason, "intent": {"topic": intent["topic"], "rules": intent["rules"]}}


def predict(model, text):
    tokens = words(text, str.maketrans(model["normalize"]), set(model["stop"]))
    vocab = model["vocab"]
    lookup = {k: i for i, k in enumerate(vocab)}
    x = vector(tokens, vocab, model["idf"], lookup)
    scores = np.asarray(model["weights"]) @ x
    order = sorted(range(len(scores)), key=lambda i: (-scores[i], i))
    first, second = order[:2]
    fraction = sum("w:" + w in lookup for w in tokens) / max(1, len(tokens))
    competitor = scores[second]
    if model.get("rejectWeights") is not None:
        competitor = max(competitor, np.dot(model["rejectWeights"], x))
    margin = float(scores[first] - competitor)
    policy = model["policy"]
    accepted = scores[first] >= policy["minScore"] and margin >= policy["minMargin"] and fraction >= policy["minKnownFraction"]
    raw = {"topic": model["topics"][first] if accepted else None, "score": round(float(scores[first]), 6),
           "margin": round(margin, 6)}
    return apply_intent(model, text, raw, model["topics"][first], fraction)


def evaluate(model, heldout):
    rows = [(q, topic) for topic, qs in heldout["heldout"].items() for q in qs]
    rows += [(q, None) for q in heldout["outside"]]
    result = [{"question": q, "expected": topic, **predict(model, q)} for q, topic in rows]
    inside = [r for r in result if r["expected"] is not None]
    outside = [r for r in result if r["expected"] is None]
    return {"inDomain": len(inside), "correct": sum(r["topic"] == r["expected"] for r in inside),
            "inDomainAbstained": sum(r["topic"] is None for r in inside), "outside": len(outside),
            "outsideAbstained": sum(r["topic"] is None for r in outside), "cases": result}
