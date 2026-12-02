"""Fit a small supervised router for typed framework questions using only NumPy."""
from collections import Counter
from hashlib import sha256
import json
import math
import re
import unicodedata

import numpy as np


LATIN_FOLDS = dict(zip("āīūṛṝḷśṣṭḍṇṅñṃṁḥ", "aiurrlsstdngnmmh", strict=True))
FOLDS = str.maketrans(LATIN_FOLDS)
STOP = set(("a an the of for with in to is are which what how who do does and or two "
            "ka ke ki kya se ko liye mein mai hai hain ho mujhe please bhi hum why "
            "me my on this that it our aap batao").split())
TOKEN = re.compile(r"[a-z0-9\u0900-\u097f]+")
POLICY = {"minScore": 0.20, "minMargin": 0.065, "minKnownFraction": 0.34}
LAMBDA = 0.35


def words(text):
    normalized = unicodedata.normalize("NFC", text).lower().translate(FOLDS)
    return [w for w in TOKEN.findall(normalized) if len(w) > 1 and w not in STOP]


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


def train(questions):
    topics = list(questions)
    samples = [(words(q), i) for i, topic in enumerate(topics) for q in questions[topic]]
    freq = Counter(key for ws, _ in samples for key in features(ws))
    vocab = sorted(freq)
    lookup = {k: i for i, k in enumerate(vocab)}
    idf = [round(1 + math.log((1 + len(samples)) / (1 + freq[k])), 6) for k in vocab]
    x = np.array([vector(tokens, vocab, idf, lookup) for tokens, _ in samples])
    y = np.eye(len(topics))[[i for _, i in samples]]
    # The dual system is small because its dimension is the number of questions.
    weights = (x.T @ np.linalg.solve(x @ x.T + LAMBDA * np.eye(len(samples)), y)).T
    return {
        "schema": "recognition-framework-question-router-v1", "topics": topics,
        "trainingCount": len(samples), "regularization": LAMBDA, "policy": POLICY, "stop": sorted(set(STOP)),
        "normalize": LATIN_FOLDS,
        "vocab": vocab, "idf": idf, "weights": weights.round(6).tolist(),
        "trainingSHA256": sha256(json.dumps(questions, ensure_ascii=False, sort_keys=True).encode()).hexdigest(),
    }


def predict(model, text):
    tokens = words(text)
    vocab = model["vocab"]
    lookup = {k: i for i, k in enumerate(vocab)}
    x = vector(tokens, vocab, model["idf"], lookup)
    scores = np.asarray(model["weights"]) @ x
    order = sorted(range(len(scores)), key=lambda i: (-scores[i], i))
    first, second = order[:2]
    fraction = sum("w:" + w in lookup for w in tokens) / max(1, len(tokens))
    margin = float(scores[first] - scores[second])
    policy = model["policy"]
    accepted = scores[first] >= policy["minScore"] and margin >= policy["minMargin"] and fraction >= policy["minKnownFraction"]
    return {"topic": model["topics"][first] if accepted else None, "score": round(float(scores[first]), 6),
            "margin": round(margin, 6)}


def evaluate(model, heldout):
    rows = [(q, topic) for topic, qs in heldout["heldout"].items() for q in qs]
    rows += [(q, None) for q in heldout["outside"]]
    result = [{"question": q, "expected": topic, **predict(model, q)} for q, topic in rows]
    inside = [r for r in result if r["expected"] is not None]
    outside = [r for r in result if r["expected"] is None]
    return {"inDomain": len(inside), "correct": sum(r["topic"] == r["expected"] for r in inside),
            "inDomainAbstained": sum(r["topic"] is None for r in inside), "outside": len(outside),
            "outsideAbstained": sum(r["topic"] is None for r in outside), "cases": result}
