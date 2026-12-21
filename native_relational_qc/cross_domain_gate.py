"""Fresh-seed model-selection continuation of classical-to-quantum transfer.

No target scenario chooses or modifies either gate. The declared matched base
gate sees the same candidates except the two donor-dependent policies.
"""
from __future__ import annotations

import argparse
from collections import Counter,deque
import hashlib
import json
from pathlib import Path

from native_relational_qc import cross_domain_transfer as tr

HERE=Path(__file__).resolve().parent
PROTOCOL=HERE/"cross_domain_gate_manifest.json"
BASE=tr.EXPERTS+("ideal_family_bayes","local_context","local_global")
TRANSFER=BASE+("donor_context","donor_warm")
REPORT=TRANSFER+("model_gate","transfer_gate","regime_family_bayes")


def selected(history,options,min_history):
    if len(history)<min_history:
        return "ideal_family_bayes"
    return min(options,key=lambda x:(sum(row[x] for row in history),options.index(x)))


def gate_run(segments,cfg,protocol,selection,source_global,source_context,priors,trace=False):
    local=tr.learner(selection["context_config"],cfg)
    global_local=tr.learner(selection["global_config"],cfg)
    history=deque(maxlen=protocol["gate_window"])
    source_hash=tr.digest(source_context.state())
    windows=[str(n) for n in protocol["prefix_episodes"]]+["all"]+[f"segment_{i}" for i in range(len(segments))]
    stats={w:{"episodes":0,"labels":0,"brier_numerator":dict.fromkeys(REPORT,0),
              "probability_mse_numerator":dict.fromkeys(REPORT,0),
              "model_choices":Counter(),"transfer_choices":Counter()} for w in windows}
    h=hashlib.sha256(); receipts=[]; index=0
    ideal=priors["1"]
    for j,(factor,episodes) in enumerate(segments):
        for ep in episodes:
            x=ep._replace(identity="",successes=None,true_cutoff=None)
            p=dict(zip(tr.EXPERTS,tr.forecasts(x.n,x.k),strict=True))
            p["ideal_family_bayes"]=tr.model_bayes(x.n,x.k,ideal)
            p["local_context"]=local.predict(x)
            p["local_global"]=global_local.predict(x)
            p["donor_context"]=source_context.predict(x)
            p["donor_warm"]=local.predict(x,source_context,cfg["transfer_prior"])
            cold_choice=selected(history,BASE,protocol["gate_min"])
            transfer_choice=selected(history,TRANSFER,protocol["gate_min"])
            p["model_gate"]=p[cold_choice]
            p["transfer_gate"]=p[transfer_choice]
            # Diagnostic oracle knows the generating contrast family, not phase.
            # It is unavailable to both of the actual controllers.
            p["regime_family_bayes"]=tr.model_bayes(x.n,x.k,priors[factor])
            losses={k:tr.brier_sum(v,ep) for k,v in p.items()}
            for w,stat in stats.items():
                if w.isdigit() and index>=int(w) or w.startswith("segment_") and w!=f"segment_{j}":
                    continue
                stat["episodes"]+=1;stat["labels"]+=ep.m
                stat["model_choices"][cold_choice]+=1;stat["transfer_choices"][transfer_choice]+=1
                for k in REPORT:
                    stat["brier_numerator"][k]+=losses[k]
                    stat["probability_mse_numerator"][k]+=(p[k]*tr.D-ep.true_cutoff*tr.S)**2
            h.update(tr.canonical([j,ep,p,cold_choice,transfer_choice])+b"\n")
            if trace:
                receipts.append([ep.identity,p,cold_choice,transfer_choice])
            # All alternatives predicted before the next label block arrives.
            history.append({k:losses[k] for k in TRANSFER})
            local.update(ep);global_local.update(ep);index+=1
    for stat in stats.values():
        stat["brier_denominator"]=stat["labels"]*tr.S*tr.S
        stat["probability_mse_denominator"]=stat["episodes"]*(tr.S*tr.D)**2
    tr.require(tr.digest(source_context.state())==source_hash,"source changed")
    return {"windows":stats,"record_sha256":h.hexdigest(),"donor_sha256":source_hash,
            **({"receipts":receipts} if trace else {})}


def run(directory):
    protocol=json.loads(PROTOCOL.read_text())
    for f,key in (("cross_domain_transfer.py","previous_runner_sha256"),
                  ("cross_domain_transfer_manifest.json","previous_manifest_sha256"),
                  ("cross_domain_transfer_certificate.json","previous_certificate_sha256")):
        tr.require(tr.sha(HERE/f)==protocol[key],"previous campaign pin changed")
    cfg=json.loads(tr.MANIFEST.read_text())
    split,_=tr.source_episodes(directory,cfg)
    selection,sg,sc=tr.fit_source(split,cfg)
    previous=json.loads((HERE/"cross_domain_transfer_certificate.json").read_text())
    tr.require(tr.digest(sc.state())==previous["source"]["donor_state_sha256"],"donor replay mismatch")
    native,records=tr.native_experiments(cfg)
    priors={factor:tuple(tr.probability_cutoff(native[cfg["widths"][0],j][cfg["queries"][0]],factor) for j in range(8))
            for factor in {x for seq in protocol["scenarios"].values() for x in seq}}
    result={"schema":"nrqc-fresh-cross-domain-gate-v1","hardware_job_id":None,
            "runner_sha256":tr.sha(Path(__file__)),"protocol_sha256":tr.sha(PROTOCOL),
            "previous_certificate_sha256":previous["certificate_sha256"],
            "donor_sha256":tr.digest(sc.state()),"native_records_sha256":tr.digest(records),
            "scenarios":{}}
    for name,factors in protocol["scenarios"].items():
        segments=[]
        for i,factor in enumerate(factors):
            key=f"{name}:{i}"
            # New, disjoint random-stream schedule for this follow-up.
            spec=dict(cfg,target_seed=protocol["fresh_seed"],repetitions_per_cell=protocol["repetitions_per_cell"],
                      regimes={key:factor})
            segments.append((factor,tr.quantum_episodes(spec,native,key)))
        result["scenarios"][name]=gate_run(segments,cfg,protocol,selection,sg,sc,priors)
    result["certificate_sha256"]=tr.digest(result)
    return json.loads(tr.canonical(result))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("command",choices=["train","verify"])
    p.add_argument("--data",type=Path,required=True)
    p.add_argument("--certificate",type=Path,default=HERE/"cross_domain_gate_certificate.json")
    a=p.parse_args()
    result=run(a.data)
    if a.command=="verify":
        tr.require(result==json.loads(a.certificate.read_text()),"gate replay mismatch")
        print("PASS",result["certificate_sha256"])
    else:
        with a.certificate.open("x",encoding="utf-8") as f:
            f.write(json.dumps(result,indent=2,sort_keys=True)+"\n")
        print(result["certificate_sha256"])


if __name__=="__main__":
    main()
