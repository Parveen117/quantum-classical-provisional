"""Read out single-site Clifford action on an ideal Bell pair.

All query costs count distinct exact Pauli expectations. Physical shots,
acquisition time and gate costs are outside this application.
"""
import argparse
import hashlib
import json
from collections import deque
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path

from . import stabilizer
from .compact import CompactCircuit

PROBES = tuple(a+b for a, b in product("XYZ", repeat=2))
SEED = (1, 0, 0, 0, -1, 0, 0, 0, 1)  # Phi+ in XX, XY, ... , ZZ order
CERTIFICATE = Path(__file__).with_name("bell_memory_certificate.json")
ROOT = Path(__file__).resolve().parent


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def conventional(table, gate):
    """Forward rotation of a 3x3 Bell correlation tensor, independent of NRQC."""
    x, y, z = table[:3], table[3:6], table[6:]
    minus_y = tuple(-v for v in y)
    if gate == "h":
        return z + minus_y + x
    if gate == "s":
        return minus_y + x + z
    raise ValueError("expected h or s")


def prepare(word):
    circuit = CompactCircuit(2).add("h", 0).add("cx", 0, 1)
    for gate in word:
        require(gate in ("h", "s"), "unsupported preparation")
        circuit.add(gate, 0)
    return circuit


def read(circuit, word):
    value = stabilizer.expectation(circuit, dict(enumerate(word))).value
    require(not (value.b or value.c or value.d) and value.a in (-1, 0, 1),
            "outside the stabilizer expectation alphabet")
    return int(value.a)


def signatures():
    """Enumerate the orbit by conventional transport and replay every circuit."""
    seen, rows = set(), {}
    queue = deque([("", SEED)])
    while queue:
        word, expected = queue.popleft()
        if expected in seen:
            continue
        seen.add(expected)
        circuit = prepare(word)
        actual = tuple(read(circuit, p) for p in PROBES)
        require(expected == actual, "conventional and native tensor disagreement")
        require(all(read(circuit, p) == 0 for p in ("XI", "YI", "ZI", "IX", "IY", "IZ")),
                "unexpected local polarization")
        rows[word or "id"] = actual
        for gate in "hs":
            queue.append((word+gate, conventional(expected, gate)))
    require(len(rows) == 24, "incomplete single-site Clifford orbit")
    return rows


def fixed_bank(rows):
    """Exhaustive minimum fixed subset among the nine declared settings."""
    for size in range(len(PROBES)+1):
        for columns in combinations(range(len(PROBES)), size):
            if len({tuple(row[i] for i in columns) for row in rows.values()}) == len(rows):
                return [PROBES[i] for i in columns]
    raise ValueError("indistinguishable targets")


def decision_tree(rows):
    """Minimize worst depth, then total query count at each subproblem."""
    @lru_cache(None)
    def solve(names):
        if len(names) == 1:
            return 0, 0, {"word": names[0]}
        best = None
        for i, probe in enumerate(PROBES):
            groups = {}
            for name in names:
                groups.setdefault(rows[name][i], []).append(name)
            if len(groups) < 2:
                continue
            children = {str(key): solve(tuple(group)) for key, group in groups.items()}
            depth = 1 + max(child[0] for child in children.values())
            total = len(names) + sum(child[1] for child in children.values())
            if best is None or (depth, total) < best[:2]:
                best = depth, total, {"probe": probe,
                                      "branches": {key: v[2] for key, v in children.items()}}
        require(best is not None, "indistinguishable hypotheses")
        return best
    return solve(tuple(sorted(rows)))


def diagnose(tree, acquire):
    """Conditional on the orbit and valid outer intervals for requested means."""
    path = []
    while "probe" in tree:
        probe = tree["probe"]
        path.append(probe)
        lo, hi = acquire(probe)
        require(all(type(v) in (Fraction, int) for v in (lo, hi)) and lo <= hi,
                "provide an ordered rational interval")
        branches = [child for value, child in tree["branches"].items()
                    if lo <= int(value) <= hi]
        if len(branches) != 1:
            return ("inconsistent" if not branches else "ambiguous"), None, path
        tree = branches[0]
    return "conditional", tree["word"], path


def conventional_scan(acquire):
    """Recover a determinant -1 signed permutation by scanning two rows."""
    rows, used = [], []
    for a in "XY":
        for b in "XYZ":
            j = "XYZ".index(b)
            if rows and rows[0][j]:
                continue
            value = acquire(a+b)
            used.append(a+b)
            require(value in (-1, 0, 1), "invalid exact value")
            if value:
                rows.append(tuple(value if i == j else 0 for i in range(3)))
                break
        else:
            raise ValueError("inconsistent row")
    x, y = rows
    z = tuple(x[(i+2)%3]*y[(i+1)%3] - x[(i+1)%3]*y[(i+2)%3] for i in range(3))
    return x + y + z, used


def seam():
    """The recognized ZZ component returns through the XZ complement."""
    before, intermediate, after = (prepare(w) for w in ("", "h", "hh"))
    values = [read(before, "ZZ"), read(intermediate, "ZZ"),
              read(intermediate, "XZ"), read(after, "ZZ")]
    require(values == [1, 0, 1, 1], "incorrect two-gate seam")
    return dict(initial_ZZ=values[0], intermediate_ZZ=values[1],
                intermediate_XZ=values[2], final_ZZ=values[3],
                recognized_product=0, complementary_term=values[2])


def packet():
    rows = signatures()
    fixed = fixed_bank(rows)
    worst, total, policy = decision_tree(rows)
    paths, scan_costs = {}, []
    for word, row in rows.items():
        def acquire(probe):
            x = row[PROBES.index(probe)]
            return x, x
        verdict, found, path = diagnose(policy, acquire)
        require((verdict, found) == ("conditional", word), "misidentified Clifford")
        paths[word] = path
        reconstructed, queries = conventional_scan(lambda p: row[PROBES.index(p)])
        require(reconstructed == row, "conventional scan mismatch")
        scan_costs.append(len(queries))
    require(max(map(len, paths.values())) == worst and sum(map(len, paths.values())) == total,
            "policy cost mismatch")
    # HS and SH are chronological labels. Their ZZ readings coincide.
    require(rows["hs"][-1] == rows["sh"][-1] and rows["hs"] != rows["sh"],
            "lost order witness")
    order = {p: [x, y] for p, x, y in zip(PROBES, rows["hs"], rows["sh"]) if x != y}
    # Each future ZZ row under independent local Clifford gates selects a
    # signed current tensor coordinate. Check each of the nine on every seed.
    suffixes = {"Z": (), "X": ("h",), "Y": ("sdg", "h")}
    for word, row in rows.items():
        for p, value in zip(PROBES, row):
            circuit = prepare("" if word == "id" else word)
            for site, letter in enumerate(p):
                for gate in suffixes[letter]:
                    circuit.add(gate, site)
            require(read(circuit, "ZZ") == value, "future response mismatch")
    files = ("bell_memory.py", "stabilizer.py", "pauli_engine.py", "compact.py",
             "exact.py", "large_register.py")
    hashes = {name: hashlib.sha256((ROOT/name).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
              for name in files}
    return {"schema": "nrqc-bell-memory-v1", "evidence": "ideal two-qubit simulation",
            "calculator_base": "7633434d4d4b9bae2518a0d1c0b7cc752c7580a6",
            "framework_revision": "894e64c811b0a5344b266d70bf19308008131f0e",
            "spectral_revision": "d3e4521fb76959ce2babc43e6c7ae380c031ef75",
            "source_sha256_lf": hashes, "probe_order": list(PROBES),
            "signatures": {k: list(v) for k,v in rows.items()},
            "distinct_local_profiles": 1, "distinct_ZZ_means": len({r[-1] for r in rows.values()}),
            "hs_sh_differences": order, "minimum_fixed_example": fixed,
            "adaptive_worst": worst, "adaptive_total": total, "policy": policy,
            "conventional_scan_worst": max(scan_costs), "conventional_scan_total": sum(scan_costs),
            "future_ZZ_controls": len(rows)*len(PROBES), "seam": seam()}


def verify(path=CERTIFICATE):
    expected = json.loads(Path(path).read_text(encoding="utf-8"))
    actual = packet()
    require(json.dumps(expected, sort_keys=True) == json.dumps(actual, sort_keys=True),
            "certificate mismatch")
    return actual


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--export", type=Path, help="write a new packet at an unused path")
    args = parser.parse_args()
    if args.export:
        result = packet()
        with args.export.open("x", encoding="utf-8") as dest:
            json.dump(result, dest, sort_keys=True, indent=2)
            dest.write("\n")
    else:
        result = verify()
    print("Ideal two-qubit orbit", len(result["signatures"]),
          "minimum fixed", len(result["minimum_fixed_example"]),
          "adaptive worst", result["adaptive_worst"], "total", result["adaptive_total"])
