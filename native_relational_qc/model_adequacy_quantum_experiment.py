"""Independent validation-copy equivalence gate, conditional on ideal Bernoulli law."""
from __future__ import annotations
import argparse, hashlib, json, math, random, sys
from collections import Counter
from fractions import Fraction
from pathlib import Path
try:
    from native_relational_qc import relational_quantum_comparison_finite_shot as prior
except ImportError:
    import relational_quantum_comparison_finite_shot as prior

SCHEMA="nrqc-independent-model-adequacy-v1"
SEED=2026122001
DISCOVERY=64
VALIDATION_PER_QUERY=96
CAP=DISCOVERY+2*VALIDATION_PER_QUERY
TAU=Fraction(1,8)
ALPHA=Fraction(1,20)
REPS=512
OUTSIDE_REPS=256
METHODS=("relational_early_no_validation","relational_early_validate","balanced_early_validate","balanced_mle_validate")

def cutoff(n,p,lower,alpha=ALPHA):
    """Exact integer binomial tail cutoff."""
    a,d=p.numerator,p.denominator
    if not 0<=p<=1: raise ValueError("probability")
    weights=[math.comb(n,k)*a**k*(d-a)**(n-k) for k in range(n+1)]
    bound=d**n*alpha.numerator
    total=0
    kstar=-1 if lower else n+1
    for k in (range(n+1) if lower else range(n,-1,-1)):
        total+=weights[k]
        if total*alpha.denominator>bound: break
        kstar=k
    return kstar

def equivalence_acceptance(coef,n=VALIDATION_PER_QUERY):
    """Accept only if every scientifically material one-sided deviation is rejected."""
    lo,hi=prior.enclosure(coef)
    # Lower boundary p_model-tau, upper-tail probability monotone increasing in p.
    # Upper boundary p_model+tau, lower-tail probability monotone decreasing in p.
    # Bounds crossing physical endpoint: corresponding outside alternative impossible.
    below=hi-TAU
    above=lo+TAU
    kmin=0 if below<0 else cutoff(n,below,False)
    kmax=n if above>1 else cutoff(n,above,True)
    return kmin,kmax

def validation_table(coef):
    return {(j,q):equivalence_acceptance(coef[j][q]) for j in prior.PHASES for q in prior.QUERIES}

def validation_pass(candidate, counts, table):
    return all(table[candidate,q][0]<=counts[q]<=table[candidate,q][1] for q in prior.QUERIES)

def discover(method,stream,tables,coef,ps,cap=DISCOVERY):
    counts={q:(0,0) for q in prior.QUERIES}
    survivors=set(prior.PHASES)
    for t in range(prior.BATCH,cap+1,prior.BATCH):
        q=prior.choose(method,counts,tuple(sorted(survivors)),coef,ps)
        n,k=counts[q]
        counts[q]=n+prior.BATCH,k+sum(stream[q][n:n+prior.BATCH])
        if method=="balanced_mle": continue
        survivors.intersection_update(prior.candidates(counts,tables))
        if len(survivors)<=1: return (next(iter(survivors)) if survivors else None, "candidate" if survivors else "conflict",t)
    if method=="balanced_mle":
        ll=prior.loglikes(counts,ps)
        return max(prior.PHASES,key=lambda j:ll[j]),"candidate",cap
    return None,"unresolved",cap

def outcome(method,stream,validation,tables,coef,ps,vtable):
    if method=="relational_early_no_validation":
        j,status,spent=discover("relational_completion_confidence",stream,tables,coef,ps,CAP)
        return j,"admit" if status=="candidate" else status,spent
    discovery={"relational_early_validate":"relational_completion_confidence",
               "balanced_early_validate":"balanced_confidence",
               "balanced_mle_validate":"balanced_mle"}[method]
    j,status,spent=discover(discovery,stream,tables,coef,ps)
    if status!="candidate": return j,status,spent
    passed=validation_pass(j,validation,vtable)
    return j if passed else None, "admit" if passed else "validation_refuse",spent+2*VALIDATION_PER_QUERY

def simulate(rng,px,py):
    # Independent validation stream, generated in advance before any decisions.
    d=prior.simulated_stream(rng,px,py)
    v={q:sum(rng.random()<p for _ in range(VALIDATION_PER_QUERY)) for q,p in zip(prior.QUERIES,(px,py))}
    return d,v

def run(path,reps=REPS,outside_reps=OUTSIDE_REPS,native=False):
    coef,source=prior.native_inputs(path,native)
    tables=prior.thresholds(coef); vtable=validation_table(coef)
    ps={j:{q:float(a)+float(b)*math.sqrt(2) for q,(a,b) in row.items()} for j,row in coef.items()}
    rng=random.Random(SEED)
    regimes=("in_family","off_grid_phase","dephased","near_grid_phase")
    results={regime:{m:Counter() for m in METHODS} for regime in regimes}
    for regime in regimes:
        for j in (prior.PHASES if regime!="dephased" else (0,)):
            if regime=="in_family": px,py=(ps[j][q] for q in prior.QUERIES); truth=j; n=reps
            elif regime=="dephased": px=py=.5; truth=None; n=8*outside_reps
            else:
                phi=(j+(.5 if regime=="off_grid_phase" else .125))*math.pi/4
                px,py=((1+f(phi))/2 for f in (math.cos,math.sin)); truth=None;n=outside_reps
            for _ in range(n):
                stream,val=simulate(rng,px,py)
                for m in METHODS:
                    pred,status,spent=outcome(m,stream,val,tables,coef,ps,vtable)
                    assert spent<=CAP
                    c=results[regime][m];c["trials"]+=1;c["shots_total"]+=spent;c[status]+=1
                    if status=="admit":
                        if truth is not None:c["correct" if pred==truth else "wrong"]+=1
                        else:c["out_of_family_admit"]+=1
    # Analytic material-violation certificate: midpoint grid mismatch and
    # dephased state are outside the tolerance box of every declared model.
    # sin²(pi/16)=(1-cos(pi/8))/2 > 1/32 because cos²(pi/8)<7/8<(15/16)^2.
    assert Fraction(7,8)<Fraction(15,16)**2
    assert (2+prior.SQ_HI)/4<Fraction(7,8)
    assert Fraction(1,32)==2*TAU**2
    assert Fraction(1,4)>2*TAU**2
    record={
        "schema":SCHEMA,"evidence_class":"IDEAL_FINITE_SHOT_MONTE_CARLO","hardware_job_id":None,
        "source":source,"script_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "seed":SEED,"per_phase_trials":reps,"per_phase_outside_trials":outside_reps,
        "discovery_cap":DISCOVERY,"validation_per_query":VALIDATION_PER_QUERY,"total_cap":CAP,
        "tolerance":str(TAU),"material_violation_pass_bound":str(ALPHA),
        "validation_intervals":[[j,q,*v] for (j,q),v in sorted(vtable.items())],
        "material_violation_certificate":{
          "midpoint_min_squared_euclidean_distance_gt":"1/32",
          "max_coordinate_tolerance_squared_times_two":str(2*TAU**2),
          "dephased_squared_euclidean_distance":"1/4",
          "scope":"all midpoint phases and dephased states, not all non-family states"},
        "results":results,
        "scope":"Independent validation proves a conditional probability bound for materially out-of-tolerance models, not exact family membership or general model adequacy."
    }
    return dict(record,certificate_sha256=prior.sha(record))

def verify(path,candidate,native=False):
    body={k:v for k,v in candidate.items() if k!="certificate_sha256"}
    return prior.sha(body)==candidate["certificate_sha256"] and prior.sha(run(path,candidate["per_phase_trials"],candidate["per_phase_outside_trials"],native))==prior.sha(candidate)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("archive");p.add_argument("--out",type=Path)
    p.add_argument("--verify",type=Path);p.add_argument("--native-replay",action="store_true")
    p.add_argument("--reps",type=int,default=REPS);p.add_argument("--outside-reps",type=int,default=OUTSIDE_REPS)
    a=p.parse_args()
    if a.verify:
        ok=verify(a.archive,json.loads(a.verify.read_text()),a.native_replay);print("PASS" if ok else "FAIL");return 0 if ok else 1
    r=run(a.archive,a.reps,a.outside_reps,a.native_replay);out=json.dumps(r,indent=2,sort_keys=True,allow_nan=False)+"\n"
    if a.out:a.out.write_text(out)
    else:print(out)
    return 0

if __name__=="__main__":sys.exit(main())
