"""Finite-shot comparison on archived exact NRQC GHZ phase hypotheses.

This is a seeded ideal measurement simulation, not execution on a physical QPU.
The same candidate family, available measurements, shot cap and per-trial
random streams are used by all policies. Confidence sets use conservative
exact rational binomial rejection bounds over all permissible checkpoints.
"""
from __future__ import annotations
import argparse
from collections import Counter
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import random
import sys

from native_relational_qc.relational_quantum_calculator import sha, verify as native_verify

SCHEMA = "nrqc-finite-shot-comparison-v1"
SEED = 2261220
PHASES = tuple(range(8))
QUERIES = ("X_all", "Y0X")
BATCH = 8
CAPS = (32, 64, 128, 256)
MAX_SHOTS = CAPS[-1]
ALPHA = Fraction(1, 20)
CHECKPOINTS = MAX_SHOTS // BATCH
TAIL_ALPHA = ALPHA / (2 * len(QUERIES) * CHECKPOINTS)
# Certified rational enclosure for sqrt(2); assertion is exact.
SQ_LO = Fraction(1414213562373095, 10**15)
SQ_HI = Fraction(1414213562373096, 10**15)
assert SQ_LO * SQ_LO < 2 < SQ_HI * SQ_HI

METHODS = ("balanced_mle", "balanced_confidence", "bayesian_information_confidence", "relational_completion_confidence")


def native_inputs(path, check_native=False):
    raw = Path(path).read_bytes()
    obj = json.loads(raw)
    if obj["schema"] != "nrqc-relational-observer-v1" or obj["evidence_class"] != "LOCAL_IDEAL_CALCULATION":
        raise ValueError("not an exact native archive")
    if obj["hardware_job_id"] is not None or sha({k:v for k,v in obj.items() if k != "certificate_sha256"}) != obj["certificate_sha256"]:
        raise ValueError("archive integrity")
    signatures = [{int(j): s for j,s in e["signatures"].items()} for e in obj["experiments"]]
    if len(signatures) != 2 or set(e["width"] for e in obj["experiments"]) != {2,2056} or signatures[0] != signatures[1]:
        raise ValueError("required exact two-width signatures")
    if check_native and not native_verify(obj):
        raise ValueError("native backend replay failed")
    probs = {}
    for phase in PHASES:
        probs[phase] = {}
        for q in QUERIES:
            a,b = map(Fraction, signatures[0][phase][q])
            probs[phase][q] = ((1+a)/2, b/2)
    return probs, {
        "file_sha256": hashlib.sha256(raw).hexdigest(),
        "native_certificate_sha256": obj["certificate_sha256"],
        "source_revision":obj["native_reference_revision"],
        "widths":[e["width"] for e in obj["experiments"]],
        "native_backend_replayed": check_native,
        "query_probabilities_qsqrt2": {str(j):{q:list(map(str,p)) for q,p in row.items()} for j,row in probs.items()}
    }


def enclosure(coef):
    a,b = coef
    lo,hi = sorted((a+b*SQ_LO, a+b*SQ_HI))
    if lo<0 or hi>1:
        raise ValueError("invalid probability")
    return lo,hi


def rational_cutoff(n, p, lower):
    """Largest k for lower-tail or smallest k for upper-tail rejection.

    The integer comparison exactly proves a one-sided tail is <= TAIL_ALPHA.
    """
    a,d = p.numerator,p.denominator
    weights = [math.comb(n,k)*a**k*(d-a)**(n-k) for k in range(n+1)]
    limit_num = d**n * TAIL_ALPHA.numerator
    den = TAIL_ALPHA.denominator
    running=0
    cutoff = -1 if lower else n+1
    for k in (range(n+1) if lower else range(n,-1,-1)):
        running += weights[k]
        if running*den <= limit_num:
            cutoff=k
        else:
            break
    return cutoff


def thresholds(probs):
    # For lower-tail rejection we use the smaller p bound (largest lower-tail
    # probability); for upper-tail rejection use the larger p bound.
    tables={}
    cache={}
    for phase in PHASES:
        for q in QUERIES:
            lo,hi=enclosure(probs[phase][q])
            for n in range(0,MAX_SHOTS+1,BATCH):
                key=(lo,hi,n)
                if key not in cache:
                    cache[key] = (rational_cutoff(n,lo,True),rational_cutoff(n,hi,False)) if n else (-1,1)
                tables[phase,q,n] = cache[key]
    return tables


def candidates(counts, tables):
    out=[]
    for phase in PHASES:
        if all(tables[phase,q,n][0] < k < tables[phase,q,n][1] for q,(n,k) in counts.items()):
            out.append(phase)
    return tuple(out)


def loglikes(counts, ps):
    ll=[]
    for phase in PHASES:
        value=0.0
        for q,(n,k) in counts.items():
            p=ps[phase][q]
            if (p==0.0 and k) or (p==1.0 and n-k):
                value=-math.inf
                break
            if k and p>0: value+=k*math.log(p)
            if n-k and p<1: value+=(n-k)*math.log1p(-p)
        ll.append(value)
    return ll


def entropy(p):
    return 0.0 if p <= 0.0 or p >= 1.0 else -(p*math.log(p)+(1-p)*math.log1p(-p))


def choose(method, counts, compatible, coef, ps):
    if method.startswith("balanced"):
        return min(QUERIES,key=lambda q:(counts[q][0], QUERIES.index(q)))
    if method.startswith("bayesian"):
        ll=loglikes(counts,ps)
        mx=max(ll)
        if mx == -math.inf: return min(QUERIES,key=lambda q: counts[q][0])
        ww=[math.exp(x-mx) for x in ll]
        ss=sum(ww)
        w=[x/ss for x in ww]
        info={q:entropy(sum(w[j]*ps[j][q] for j in PHASES))-sum(w[j]*entropy(ps[j][q]) for j in PHASES) for q in QUERIES}
        # Standard posterior information gain per ideal Bernoulli copy;
        # uniform prior, no label-dependent parameter or test fitting.
        return max(QUERIES,key=lambda q:(info[q],-counts[q][0],-QUERIES.index(q)))
    if method.startswith("relational"):
        # Recognition completion: minimize largest exact-equality class of the
        # still compatible hypotheses. More measurements on a tied observable
        # receive no priority over a less sampled observable.
        def score(q):
            return (max(Counter(coef[j][q] for j in compatible).values()),counts[q][0],QUERIES.index(q))
        return min(QUERIES,key=score)
    raise ValueError(method)


def trace(method, streams, tables, coef, ps):
    counts={q:(0,0) for q in QUERIES}
    # Maintain rejection history, since the certificate is simultaneously valid
    # at all checkpoints (rejection cannot be silently forgotten).
    survivors=set(PHASES)
    stable=None
    output={}
    for t in range(BATCH,MAX_SHOTS+1,BATCH):
        if stable is None or method=="balanced_mle":
            q=choose(method, counts, tuple(sorted(survivors)),coef,ps)
            n,k=counts[q]
            counts[q]=(n+BATCH,k+sum(streams[q][n:n+BATCH]))
            survivors.intersection_update(candidates(counts,tables))
            if method!="balanced_mle":
                if len(survivors)<=1:
                    stable=(min(survivors) if survivors else None, "admit" if survivors else "conflict",t)
        if t in CAPS:
            if method=="balanced_mle":
                ll=loglikes(counts,ps)
                output[t]=(max(PHASES,key=lambda j:ll[j]),"forced",t)
            else:
                output[t]=stable if stable is not None else (None,"unresolved",t)
    return output


def simulated_stream(rng, px, py):
    return {q:[int(rng.random()<p) for _ in range(MAX_SHOTS)] for q,p in zip(QUERIES,(px,py))}


def add(agg, outcomes, truth):
    for cap, (phase,status,shots) in outcomes.items():
        c=agg.setdefault(str(cap),Counter())
        c["trials"]+=1
        c["shots_total"]+=shots
        c[status]+=1
        if status in ("admit","forced"):
            c["in_family_decisions"]+=1
            if truth is not None:
                c["correct" if phase==truth else "wrong"]+=1
        if truth is not None and (status=="conflict" or (status=="admit" and phase!=truth)):
            c["wrong_or_conflict"]+=1


def run(path, reps=1024, outside_reps=256, check_native=False):
    coef, source=native_inputs(path,check_native)
    tables=thresholds(coef)
    ps={j:{q:float(a)+float(b)*math.sqrt(2) for q,(a,b) in row.items()} for j,row in coef.items()}
    rng=random.Random(SEED)
    pool={s:{m:{} for m in METHODS} for s in ("in_family","off_grid_phase","dephased")}
    for regime in pool:
        true_phases=PHASES if regime!="dephased" else (0,)
        for j in true_phases:
            if regime=="in_family":
                px,py=(ps[j][q] for q in QUERIES); count=reps; truth=j
            elif regime=="off_grid_phase":
                phi=(j+0.5)*math.pi/4
                px,py=((1+fn(phi))/2 for fn in (math.cos,math.sin));count=outside_reps;truth=None
            else:
                px=py=.5;count=outside_reps*8;truth=None
            for _ in range(count):
                streams=simulated_stream(rng,px,py)
                for m in METHODS:
                    add(pool[regime][m],trace(m,streams,tables,coef,ps),truth)
    # Checkpoint tables include all exact inequalities; independent replay
    # regenerates them and every simulation from the declared seed.
    cutoff_record=[[j,q,n,*v] for (j,q,n),v in sorted(tables.items())]
    record={
        "schema":SCHEMA,
        "evidence_class":"IDEAL_FINITE_SHOT_MONTE_CARLO",
        "hardware_job_id":None,
        "source":source,
        "seed":SEED,"caps":CAPS,"batch":BATCH,
        "per_phase_trials":reps,"out_of_family_per_phase_trials":outside_reps,
        "confidence":{"alpha":str(ALPHA),"per_tail_alpha":str(TAIL_ALPHA),
                       "simultaneous_tests_per_true_phase":2*len(QUERIES)*CHECKPOINTS,
                       "sqrt2_enclosure":[str(SQ_LO),str(SQ_HI)],
                       "cutoffs_sha256":sha(cutoff_record)},
        "results":pool,
        "scope":"eight ideal GHZ states; balanced MLE fixed budget and matched confidence-gate fixed/adaptive policies; not hardware, speedup, or unrestricted quantum state estimation",
    }
    return dict(record,certificate_sha256=sha(record))


def verify(archive, candidate, native=False):
    retained={k:v for k,v in candidate.items() if k!="certificate_sha256"}
    return sha(retained)==candidate["certificate_sha256"] and sha(run(archive,candidate["per_phase_trials"],candidate["out_of_family_per_phase_trials"],native))==sha(candidate)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive")
    p.add_argument("--out",type=Path)
    p.add_argument("--verify",type=Path)
    p.add_argument("--native-replay",action="store_true")
    p.add_argument("--reps",type=int,default=1024)
    p.add_argument("--outside-reps",type=int,default=256)
    args=p.parse_args()
    if args.verify:
        ok=verify(args.archive,json.loads(args.verify.read_text()),args.native_replay)
        print("PASS" if ok else "FAIL")
        return 0 if ok else 1
    r=run(args.archive,args.reps,args.outside_reps,args.native_replay)
    data=json.dumps(r,indent=2,sort_keys=True,allow_nan=False)+"\n"
    if args.out:args.out.write_text(data)
    else:print(data)
    return 0

if __name__=="__main__":sys.exit(main())
