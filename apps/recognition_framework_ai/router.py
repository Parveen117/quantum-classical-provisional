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
            clauses[-1].append(token)
    return clauses


def relational_intent(model, text):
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

    def contains(phrase, active=False):
        needle = intent_clauses(phrase, model)[0]
        if not needle:
            return False
        for clause in clauses:
            for i in range(len(clause) - len(needle) + 1):
                if clause[i:i + len(needle)] != needle:
                    continue
                before = set(clause[max(0, i - 4):i])
                after = set(clause[i + len(needle):i + len(needle) + 3])
                negated = bool(before & negators) and not bool(before & uncertainty)
                negated |= bool(after & hindi_negators)
                if not active or not negated:
                    return True
        return False

    hits = {name: any(contains(term) for term in terms) for name, terms in policy["groups"].items()}
    active_groups = {"forwardOperation", "reverseOperation", "forwardResult", "reverseTarget", "reverseQuestion", *policy["outsideGroups"]}
    for group in active_groups:
        hits[group] = any(contains(term, active=True) for term in policy["groups"][group])
    outside = [group for group in policy["outsideGroups"] if hits[group]]
    if outside:
        return {"topic": None, "blocked": True, "reason": "unsupported_scope", "rules": outside, "hits": hits}

    if hits["sandhi"]:
        forward, reverse = hits["forwardOperation"], hits["reverseOperation"]
        if forward and reverse:
            return {"topic": None, "blocked": True, "reason": "ambiguous_intent", "rules": ["sandhi-direction-conflict"], "hits": hits}
        if reverse or hits["reverseQuestion"] or (hits["reverseTarget"] and not forward):
            return {"topic": "reverse", "blocked": False, "reason": "antecedents_requested", "rules": ["sandhi-surface-to-pairs"], "hits": hits}
        if forward or hits["forwardResult"]:
            return {"topic": "join", "blocked": False, "reason": "surface_requested", "rules": ["sandhi-pair-to-surface"], "hits": hits}

    matched = [rule for rule in policy["rules"] if all(hits[group] for group in rule["all"])]
    topics = list(dict.fromkeys(rule["topic"] for rule in matched))
    if len(topics) > 1:
        return {"topic": None, "blocked": True, "reason": "ambiguous_intent", "rules": [r["id"] for r in matched], "hits": hits}
    return {"topic": topics[0] if topics else None, "blocked": False,
            "reason": "relational_scope" if topics else "statistical_proposal",
            "rules": [r["id"] for r in matched], "hits": hits}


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
