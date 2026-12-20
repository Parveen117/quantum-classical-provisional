"""Bounded observation admission and planning over an explicit ideal GHZ phase family.

Uses the existing NRQC calculate() interface, not a substitute simulator.
Run with the quantum repo on PYTHONPATH (or installed) under Python 3.12.
"""
from __future__ import annotations

import argparse
from fractions import Fraction
import hashlib
from itertools import combinations
import json
from pathlib import Path
from typing import Iterable

REFERENCE_REVISION = "e278fc308757299840240f05cc1013ccdff899c6"
SCHEMA = "nrqc-relational-observer-v1"
PHASES = tuple(range(8))
QUERY_ORDER = ("X_all", "Y0X", "Y1X", "Z0", "ZZ_end")
NO_PHASE = ("Z0", "ZZ_end")
REAL_BASIS = "1,sqrt(2),i,i*sqrt(2)"


def exact(a=0, b=0):
    """Canonical real Q(sqrt(2)) coefficient pair as rational strings."""
    return (str(Fraction(a)), str(Fraction(b)))


COS = (exact(1), exact(0, "1/2"), exact(), exact(0, "-1/2"),
       exact(-1), exact(0, "-1/2"), exact(), exact(0, "1/2"))
SIN = (exact(), exact(0, "1/2"), exact(1), exact(0, "1/2"),
       exact(), exact(0, "-1/2"), exact(-1), exact(0, "-1/2"))


def canonical_json(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False)


def sha(obj):
    return hashlib.sha256(canonical_json(obj).encode()).hexdigest()


def request(width: int, phase: int):
    if type(width) is not int or not 2 <= width <= 2056:
        raise ValueError("width must be an integer in 2..2056")
    if type(phase) is not int or phase not in PHASES:
        raise ValueError("phase must be an integer in 0..7")
    ops = [["h", [0]]] + [["cx", [i, i + 1]] for i in range(width - 1)]
    ops += [["t" if phase <= 4 else "tdg", [0]]] * min(phase, 8 - phase)
    x = {str(i): "X" for i in range(width)}
    queries = [x, {**x, "0": "Y"}, {**x, "1": "Y"}, {"0": "Z"},
               {"0": "Z", str(width - 1): "Z"}]
    return dict(schema="nrqc-calculator-v1", backend="clifford_t", n_qubits=width,
                operations=ops, queries=[
                    dict(id=id_, kind="expectation", paulis=p)
                    for id_, p in zip(QUERY_ORDER, queries)
                ])


def predicted_signature(phase):
    """Analytic reference independent of the native implementation."""
    return dict(zip(QUERY_ORDER, (COS[phase], SIN[phase], SIN[phase], exact(), exact(1))))


def native_signature(width, phase):
    from native_relational_qc.calculator import calculate, validate

    req = request(width, phase)
    result = calculate(req)
    if (result.get("status") != "completed"
            or result.get("evidence_class") != "LOCAL_IDEAL_CALCULATION"
            or result.get("hardware_job_id") is not None
            or result.get("backend") != "clifford_t"
            or result.get("request_sha256") != sha(validate(req)[1])):
        raise ValueError("native calculation failed or provenance mismatched")
    out = {}
    for ans in result.get("answers", []):
        if (ans.get("status") != "completed" or ans.get("algebraically_exact") is not True
                or ans.get("kind") != "expectation" or ans["id"] in out):
            raise ValueError("native answer incomplete, non-exact or repeated")
        val = ans["value"]["exact"]
        if val["basis"] != REAL_BASIS or len(val["coefficients"]) != 4:
            raise ValueError("unexpected algebraic basis")
        a, b, c, d = map(Fraction, val["coefficients"])
        if c or d:
            raise ValueError("expectation not real")
        out[ans["id"]] = exact(a, b)
    if set(out) != set(QUERY_ORDER) or out != predicted_signature(phase):
        raise ValueError("mismatch against analytic GHZ reference")
    return out, dict(request_sha256=result["request_sha256"],
                     circuit_sha256=result["circuit_sha256"],
                     answer_sha256=sha(out))


def compatible(signatures, observation: Iterable):
    """Observations are exact ideal expectations, NOT one-shot outcomes."""
    records = list(observation)
    if any(id_ not in QUERY_ORDER for id_, _ in records):
        raise ValueError("unknown observation")
    # Conflicting genuine repeat declarations constrain every compatible world.
    canon = [(id_, exact(*value)) for id_, value in records]
    current = tuple(j for j in PHASES
                    if all(signatures[j][id_] == value for id_, value in canon))
    return current


def claim(candidates, phase):
    """Four admission statuses; empty feasible family is conflict, not explosion."""
    if phase not in PHASES:
        raise ValueError("claim outside declared family")
    if not candidates:
        return "conflict"
    if phase not in candidates:
        return "refute_only"
    if len(candidates) == 1:
        return "support_only"
    return "neither"


def partitions(signatures, candidates, ids):
    groups = {}
    for j in candidates:
        key = tuple(signatures[j][id_] for id_ in ids)
        groups.setdefault(key, []).append(j)
    return list(groups.values())


def minimum_separators(signatures, candidates=PHASES, available=QUERY_ORDER):
    """Exhaustively verify minimum nonadaptive cardinality, for this finite pool."""
    candidates, available = tuple(candidates), tuple(available)
    checked = []
    for size in range(len(available) + 1):
        winners = []
        for ids in combinations(available, size):
            groups = partitions(signatures, candidates, ids)
            success = len(groups) == len(candidates)
            checked.append({"ids": list(ids), "separates": success, "groups": groups})
            if success:
                winners.append(list(ids))
        if winners:
            return {"minimum": size, "sets": winners, "witnesses": checked}
    return {"minimum": None, "sets": [], "witnesses": checked}


def choose_next(signatures, candidates, used=()):
    """Minimize largest remaining bucket; then stable declared ordering."""
    candidates = tuple(candidates)
    if len(candidates) < 2:
        return None
    choices = []
    for index, id_ in enumerate(QUERY_ORDER):
        if id_ in used:
            continue
        groups = partitions(signatures, candidates, [id_])
        worst = max(map(len, groups))
        if worst < len(candidates):
            choices.append((worst, index, id_))
    return min(choices)[2] if choices else None


def adaptive_trace(signatures, hidden, initial=()):
    readings = [(q, signatures[hidden][q]) for q in initial]
    trace = [{"used": list(initial), "compatible": list(compatible(signatures, readings))}]
    while True:
        candidates = compatible(signatures, readings)
        nxt = choose_next(signatures, candidates, [q for q, _ in readings])
        if nxt is None:
            break
        readings.append((nxt, signatures[hidden][nxt]))
        trace.append({"query": nxt, "value": list(readings[-1][1]),
                      "compatible": list(compatible(signatures, readings))})
    return {"phase": hidden, "query_count": len(readings), "trace": trace,
            "final_phase_claim": claim(compatible(signatures, readings), hidden)}


def make_certificate(width):
    signatures = {}
    native_records = {}
    for j in PHASES:
        signatures[j], native_records[j] = native_signature(width, j)
    sep = minimum_separators(signatures)
    adaptive = [adaptive_trace(signatures, j, ("X_all",)) for j in PHASES]
    unit = signatures[1]
    phaseblind = [(q, unit[q]) for q in NO_PHASE]
    same_x = [("X_all", unit["X_all"])]
    resolved = same_x + [("Y0X", unit["Y0X"])]
    conflict = [("X_all", exact(1)), ("Y0X", exact(1))]
    controls = []
    for name, evidence in (("phase_blind", phaseblind), ("same_x", same_x),
                           ("resolved", resolved), ("jointly_inconsistent", conflict)):
        worlds = compatible(signatures, evidence)
        controls.append(dict(name=name, evidence=evidence, candidates=worlds,
                             phase_1_claim=claim(worlds, 1), phase_7_claim=claim(worlds, 7)))
    return dict(width=width, signatures=signatures, native_records=native_records,
                phaseblind_groups=partitions(signatures, PHASES, NO_PHASE),
                x_only_groups=partitions(signatures, PHASES, ("X_all",)),
                minimum_separators=sep, adaptive_after_x=adaptive,
                static_query_count=2*len(PHASES),
                adaptive_query_count=sum(t["query_count"] for t in adaptive),
                controls=controls)


def run(widths=(2, 2056)):
    import native_relational_qc.calculator as native

    artifact = {
        "schema": SCHEMA,
        "evidence_class": "LOCAL_IDEAL_CALCULATION",
        "hardware_job_id": None,
        "native_reference_revision": REFERENCE_REVISION,
        "native_calculator_source_sha256":
            hashlib.sha256(Path(native.__file__).read_bytes()).hexdigest(),
        "scope": "eight declared GHZ relative phases j*pi/4; ideal expectation values",
        "query_pool": QUERY_ORDER,
        "experiments": [make_certificate(width) for width in widths],
    }
    return dict(artifact, certificate_sha256=sha(artifact))


def verify(artifact):
    supplied = artifact["certificate_sha256"]
    retained = {k: v for k, v in artifact.items() if k != "certificate_sha256"}
    if supplied != sha(retained):
        return False
    # Integrity alone is insufficient: re-execute every declared native request.
    widths = tuple(e["width"] for e in artifact["experiments"])
    if not widths or len(widths) > 2 or len(set(widths)) != len(widths):
        return False
    return canonical_json(artifact) == canonical_json(run(widths))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path)
    p.add_argument("--verify", type=Path)
    p.add_argument("--small", action="store_true", help="2-qubit control only")
    args = p.parse_args()
    if args.verify is not None:
        ok = verify(json.loads(args.verify.read_text()))
        print("PASS" if ok else "FAIL")
        return 0 if ok else 1
    artifact = run((2,) if args.small else (2, 2056))
    text = json.dumps(artifact, ensure_ascii=False, sort_keys=True, indent=2)
    if args.out:
        args.out.write_text(text + "\n", encoding="utf-8")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
