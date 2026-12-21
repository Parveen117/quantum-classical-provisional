"""Classical-event to ideal quantum-readout probability transfer.

Native exact GHZ expectations generate explicitly simulated measurement bits.
No target outcomes train the frozen donor ranking or choose its configuration.
"""
from __future__ import annotations

import argparse
from collections import defaultdict, deque, namedtuple
import csv
from decimal import Decimal
from fractions import Fraction
import hashlib
import itertools
import json
from pathlib import Path
import random
from functools import lru_cache

from native_relational_qc.relational_quantum_calculator import native_signature

HERE=Path(__file__).resolve().parent
MANIFEST=HERE/"cross_domain_transfer_manifest.json"
S=10**6
D=2**32
SQ_LO=Fraction(1414213562373095,10**15)
SQ_HI=Fraction(1414213562373096,10**15)
EXPERTS=("frequency","jeffreys","laplace","beta2","beta4","boundary_jeffreys","half")
Episode=namedtuple("Episode","identity n k m successes true_cutoff")
assert SQ_LO*SQ_LO<2<SQ_HI*SQ_HI


def canonical(x):
    return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()


def digest(x):
    return hashlib.sha256(canonical(x)).hexdigest()


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(ok,msg):
    if not ok:
        raise ValueError(msg)


def rounded(n,d):
    require(d>0,"nonpositive denominator")
    q,r=divmod(n,d)
    return q+int(2*r>d or (2*r==d and q%2))


def forecasts(n,k):
    require(type(n)==int and type(k)==int and 0<=k<=n and n>0,"invalid count")
    freq=rounded(S*k,n)
    jeff=rounded(S*(2*k+1),2*n+2)
    return (freq,jeff,rounded(S*(k+1),n+2),rounded(S*(k+2),n+4),
            rounded(S*(k+4),n+8),freq if k in (0,n) else jeff,S//2)


def brier_sum(pred,ep):
    return ep.successes*(S-pred)**2+(ep.m-ep.successes)*pred**2


def rank_losses(losses):
    return tuple(S*(2*sum(y<x for y in losses)+sum(y==x for y in losses)-1) for x in losses)


def key_for(ep,mode):
    if mode=="n":
        return ep.n
    if mode=="n_edge":
        return (ep.n,"edge" if ep.k in (0,ep.n) else "interior")
    # Reflection-symmetric context: no dependence on sign convention.
    imbalance=abs(2*ep.k-ep.n)
    band="extreme" if 4*imbalance>=3*ep.n else "moderate" if 4*imbalance>=ep.n else "central"
    return (ep.n,band)


class RankLearner:
    def __init__(self,mode,rate,size,prior):
        self.mode,self.rate,self.size,self.prior=mode,rate,size,prior
        self.global_rank=None
        self.local={}
        self.updates=0

    def smooth(self,old,new):
        return new if old is None else tuple(rounded((100-self.rate)*a+self.rate*b,100)
                                            for a,b in zip(old,new,strict=True))

    def update(self,ep):
        require(0<=ep.successes<=ep.m and ep.m>0,"invalid completed label count")
        ranks=rank_losses(tuple(brier_sum(x,ep) for x in forecasts(ep.n,ep.k)))
        self.global_rank=self.smooth(self.global_rank,ranks)
        self.updates+=1
        if self.mode!="global":
            key=key_for(ep,self.mode)
            n,state=self.local.get(key,(0,None))
            self.local[key]=n+1,self.smooth(state,ranks)

    def scores(self,ep):
        if self.global_rank is None:
            return None,0
        if self.mode=="global":
            return self.global_rank,self.updates
        count,local=self.local.get(key_for(ep,self.mode),(0,None))
        if local is None:
            return self.global_rank,0
        return tuple(rounded(self.prior*g+count*l,self.prior+count)
                     for g,l in zip(self.global_rank,local,strict=True)),count

    def predict(self,ep,source=None,strength=0):
        f=forecasts(ep.n,ep.k)
        scores,count=self.scores(ep)
        if source is not None and strength:
            require(source.mode==self.mode and source.size==self.size,"incompatible transfer relation")
            upstream,_=source.scores(ep)
            if upstream is not None:
                scores=upstream if scores is None or count==0 else tuple(
                    rounded(strength*a+count*b,strength+count) for a,b in zip(upstream,scores,strict=True))
        if scores is None:
            return f[0]
        order=sorted(range(len(f)),key=lambda i:(scores[i],i))[:self.size]
        weights=(1,) if self.size==1 else (4,2,1)
        return rounded(sum(f[i]*w for i,w in zip(order,weights,strict=True)),sum(weights))

    def state(self):
        entries=[[key,n,v] for key,(n,v) in self.local.items()]
        return {"mode":self.mode,"rate":self.rate,"size":self.size,"context_prior":self.prior,
                "updates":self.updates,"global_rank":self.global_rank,
                "local":sorted(entries,key=lambda x:canonical(x[0]))}


def learner(config,cfg):
    return RankLearner(*config,cfg["context_prior"])


def source_episodes(directory,cfg):
    split={"train":[],"development":[]}
    inventory=[]
    for spec in cfg["classical_sources"]:
        path=directory/spec["filename"]
        require(sha(path)==spec["sha256"],"classical archive hash mismatch: "+spec["id"])
        groups=defaultdict(list)
        valid=missing=0
        with path.open(encoding="utf-8-sig",newline="") as f:
            for row in csv.DictReader(f):
                if spec["id"]=="pm25":
                    year,month=int(row["year"]),int(row["month"])
                else:
                    year,month=map(int,row["date"].split("-")[:2])
                value=row[spec["reading"]]
                if value.strip().upper() in ("","NA","NAN","NULL"):
                    missing+=1
                    continue
                val=Decimal(value)
                require(val.is_finite(),"nonfinite source")
                event=int(val>=Decimal(spec["event_threshold"]))
                period=month if spec["group"]=="month" else (month-1)//3+1
                part="train" if year<=spec["train_end_year"] else "development"
                groups[(part,year,period)].append(event)
                valid+=1
        counts=defaultdict(int); consumed=0; block=cfg["source_block"]
        for (part,year,period),bits in sorted(groups.items()):
            # Randomize within declared source strata only: a retrospective
            # sampling experiment, not a chronological weather forecast.
            seed=int(digest([cfg["source_seed"],spec["id"],part,year,period])[:16],16)
            random.Random(seed).shuffle(bits)
            for start in range(0,len(bits)-block+1,block):
                n=cfg["evidence_sizes"][counts[part]%len(cfg["evidence_sizes"])]
                m=cfg["outcome_block"]
                sample=bits[start:start+block]
                require(n+m<=block,"overlapping evidence and outcome")
                ident=f'{spec["id"]}:{year}:{period}:{start}'
                split[part].append(Episode(ident,n,sum(sample[:n]),m,sum(sample[-m:]),None))
                counts[part]+=1;consumed+=block
        inventory.append({"id":spec["id"],"source_sha256":spec["sha256"],"valid":valid,"missing":missing,
                          "used_in_disjoint_blocks":consumed,"unused_remainder":valid-consumed,
                          "train_episodes":counts["train"],"development_episodes":counts["development"]})
    return split,inventory


def fit_source(split,cfg):
    globals_=list(itertools.product(["global"],cfg["rank_rates"],cfg["ensemble_sizes"]))
    contexts=list(itertools.product(cfg["contexts"],cfg["rank_rates"],cfg["ensemble_sizes"]))
    configs=globals_+contexts
    models=[learner(c,cfg) for c in configs]
    losses=[0]*len(models); individual=dict.fromkeys(EXPERTS,0)
    for ep in split["train"]:
        for model in models:
            model.update(ep)
    for ep in split["development"]:
        for j,model in enumerate(models):
            losses[j]+=brier_sum(model.predict(ep),ep)
        for e,p in zip(EXPERTS,forecasts(ep.n,ep.k),strict=True):
            individual[e]+=brier_sum(p,ep)
        for model in models:
            model.update(ep)
    boundary=len(globals_)
    gi=min(range(boundary),key=lambda i:(losses[i],i))
    ci=min(range(boundary,len(models)),key=lambda i:(losses[i],i))
    chosen=min(EXPERTS,key=lambda e:(individual[e],EXPERTS.index(e)))
    return {"global_config":configs[gi],"context_config":configs[ci],"static_expert":chosen,
            "source_development_individual_loss":individual,
            "configurations":[{"config":c,"loss_numerator":l,"updates":model.updates}
                              for c,l,model in zip(configs,losses,models,strict=True)],
            "development_loss_denominator":sum(e.m for e in split["development"])*S*S,
            "global_state":models[gi].state(),"context_state":models[ci].state()},models[gi],models[ci]


def probability_cutoff(coef,attenuation):
    # Expectation a+b sqrt(2) -> p=(1+visibility*expectation)/2.
    a,b=map(Fraction,coef)
    factor=Fraction(attenuation)
    lo,hi=sorted(((1+factor*(a+b*SQ_LO))/2,(1+factor*(a+b*SQ_HI))/2))
    require(0<=lo<=hi<=1,"invalid native probability enclosure")
    lower,upper=int(lo*D),int(hi*D)
    require(lower==upper,"32-bit threshold not certified")
    return lower


def native_experiments(cfg):
    for name,expected in cfg["native_source_sha256"].items():
        require(sha(HERE/name)==expected,"native source changed: "+name)
    signatures={}
    traces=[]
    for width in cfg["widths"]:
        for phase in range(8):
            sig,rec=native_signature(width,phase)
            key=(width,phase)
            signatures[key]=sig
            traces.append({"width":width,"phase":phase,"signature":sig,**rec})
    for phase in range(8):
        require(len({digest(signatures[w,phase]) for w in cfg["widths"]})==1,"width signatures differ")
    return signatures,traces


def quantum_episodes(cfg,signatures,regime):
    factor=cfg["regimes"][regime]
    schedule=list(itertools.product(cfg["widths"],range(8),cfg["queries"],
                                    cfg["evidence_sizes"],range(cfg["repetitions_per_cell"])))
    rng=random.Random(int(digest([cfg["target_seed"],regime])[:16],16))
    rng.shuffle(schedule)
    out=[]
    for w,j,q,n,rep in schedule:
        cutoff=probability_cutoff(signatures[w,j][q],factor)
        m=cfg["outcome_block"]
        # Disjoint ideal synthetic shot streams for evidence and future labels.
        k=sum(rng.getrandbits(32)<cutoff for _ in range(n))
        successes=sum(rng.getrandbits(32)<cutoff for _ in range(m))
        out.append(Episode(f"{w}:{j}:{q}:{n}:{rep}",n,k,m,successes,cutoff))
    return out


@lru_cache(maxsize=None)
def model_bayes(n,k,cutoffs):
    # Uniform prior over phase candidates; integer posterior weights. This
    # domain specialist sees the candidate family, never the hidden phase.
    weights=[p**k*(D-p)**(n-k) for p in cutoffs]
    total=sum(weights)
    if not total:
        return S//2
    return rounded(S*sum(w*p for w,p in zip(weights,cutoffs,strict=True)),D*total)


def evaluate_target(episodes,cfg,selection,source_global,source_context,ideal_prior,current_prior,trace=False):
    cold=learner(selection["context_config"],cfg)
    global_cold=learner(selection["global_config"],cfg)
    names=EXPERTS+("source_static","source_global_frozen","source_context_frozen","target_global_online",
                  "target_context_cold","transfer_warm","transfer_gate","ideal_family_bayes","regime_family_bayes")
    windows=[str(n) for n in cfg["prefix_episodes"]]+["all"]
    scores={w:{"episodes":0,"outcome_bits":0,"evidence_bits":0,"brier_numerator":dict.fromkeys(names,0),
               "probability_mse_numerator":dict.fromkeys(names,0),"gate_warm":0} for w in windows}
    by_n={str(n):{"episodes":0,"outcome_bits":0,"brier_numerator":dict.fromkeys(names,0)}
          for n in cfg["evidence_sizes"]}
    history=deque(maxlen=cfg["gate_window"]); h=hashlib.sha256()
    source_before=(digest(source_global.state()),digest(source_context.state()))
    receipts=[]
    for i,ep in enumerate(episodes):
        # The predictor APIs consume only n,k. No success count, native phase
        # or hidden probability participates in these calculations.
        x=ep._replace(identity="",successes=None,true_cutoff=None)
        p=dict(zip(EXPERTS,forecasts(x.n,x.k),strict=True))
        p["source_static"]=p[selection["static_expert"]]
        p["source_global_frozen"]=source_global.predict(x)
        p["source_context_frozen"]=source_context.predict(x)
        p["target_global_online"]=global_cold.predict(x)
        p["target_context_cold"]=cold.predict(x)
        p["transfer_warm"]=cold.predict(x,source_context,cfg["transfer_prior"])
        require(cold.predict(x,source_context,0)==p["target_context_cold"],"zero transport mismatch")
        use_warm=len(history)<cfg["gate_min"] or sum(history)<=0
        p["transfer_gate"]=p["transfer_warm" if use_warm else "target_context_cold"]
        p["ideal_family_bayes"]=model_bayes(x.n,x.k,ideal_prior)
        p["regime_family_bayes"]=model_bayes(x.n,x.k,current_prior)
        losses={k:brier_sum(v,ep) for k,v in p.items()}
        for w,stat in scores.items():
            if w!="all" and i>=int(w):
                continue
            stat["episodes"]+=1;stat["outcome_bits"]+=ep.m;stat["evidence_bits"]+=ep.n
            stat["gate_warm"]+=int(use_warm)
            for k,v in p.items():
                stat["brier_numerator"][k]+=losses[k]
                stat["probability_mse_numerator"][k]+=(v*D-ep.true_cutoff*S)**2
        st=by_n[str(ep.n)];st["episodes"]+=1;st["outcome_bits"]+=ep.m
        for k,v in losses.items():
            st["brier_numerator"][k]+=v
        h.update(canonical([ep,p,use_warm])+b"\n")
        if trace:
            receipts.append([ep.identity,p,use_warm])
        # Reveal outcome only after scoring all candidates.
        history.append(losses["transfer_warm"]-losses["target_context_cold"])
        cold.update(ep);global_cold.update(ep)
    for st in scores.values():
        st["brier_denominator"]=st["outcome_bits"]*S*S
        st["probability_mse_denominator"]=st["episodes"]*(S*D)**2
    for st in by_n.values():
        st["brier_denominator"]=st["outcome_bits"]*S*S
    require(source_before==(digest(source_global.state()),digest(source_context.state())),"donor mutated")
    return {"windows":scores,"by_evidence_size":by_n,"record_sha256":h.hexdigest(),
            "local_target_updates":cold.updates,"target_context_state_sha256":digest(cold.state()),
            "source_context_state_sha256":source_before[1],**({"receipts":receipts} if trace else {})}


def run(directory):
    cfg=json.loads(MANIFEST.read_text())
    split,inventory=source_episodes(directory,cfg)
    selection,source_global,source_context=fit_source(split,cfg)
    signatures,traces=native_experiments(cfg)
    width=cfg["widths"][0];query=cfg["queries"][0]
    ideal=tuple(probability_cutoff(signatures[width,j][query],"1") for j in range(8))
    result={"schema":"nrqc-classical-quantum-transfer-v1","hardware_job_id":None,
            "manifest_sha256":sha(MANIFEST),"runner_sha256":sha(Path(__file__)),
            "source":{"inventory":inventory,"train_episodes":len(split["train"]),
                      "development_episodes":len(split["development"]),
                      "source_episodes_sha256":digest(split),"selection":selection,
                      "donor_state_sha256":digest(source_context.state())},
            "native":{"revision":cfg["native_revision"],"records":traces,"threshold_denominator":D,
                      "signature_count":len(traces),"expectation_count":len(traces)*5,
                      "sqrt2_bounds":[str(SQ_LO),str(SQ_HI)]},"targets":{}}
    for regime,factor in cfg["regimes"].items():
        current=tuple(probability_cutoff(signatures[width,j][query],factor) for j in range(8))
        # X and Y probabilities have the same phase-uniform multiset for the
        # declared family. Assert this before the domain-aware baseline.
        for w in cfg["widths"]:
            for q in cfg["queries"]:
                require(sorted(probability_cutoff(signatures[w,j][q],factor) for j in range(8))==sorted(current),
                        "nonmatching marginal model prior")
        episodes=quantum_episodes(cfg,signatures,regime)
        result["targets"][regime]={"ideal_prior":ideal,"regime_prior":current,
                                   "results":evaluate_target(episodes,cfg,selection,source_global,source_context,ideal,current)}
    result["certificate_sha256"]=digest(result)
    return json.loads(canonical(result))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command",choices=["train","verify"])
    parser.add_argument("--data",type=Path,required=True)
    parser.add_argument("--certificate",type=Path,default=HERE/"cross_domain_transfer_certificate.json")
    args=parser.parse_args()
    result=run(args.data)
    if args.command=="verify":
        require(result==json.loads(args.certificate.read_text()),"transfer replay mismatch")
        print("PASS",result["certificate_sha256"])
    else:
        with args.certificate.open("x",encoding="utf-8") as f:
            f.write(json.dumps(result,indent=2,sort_keys=True)+"\n")
        print(result["certificate_sha256"])


if __name__=="__main__":
    main()
