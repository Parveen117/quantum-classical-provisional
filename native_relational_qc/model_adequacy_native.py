"""Exact NRQC model-collision witness; not a hardware experiment."""
from native_relational_qc.relational_quantum_calculator import request, native_signature, exact, sha, REAL_BASIS
from native_relational_qc.calculator import calculate,validate
from fractions import Fraction
from pathlib import Path
import argparse,json

def product_signature(width):
    req=request(width,0)
    req["operations"]=[["h",[i]] for i in range(width)]
    wanted={"X_all","Y0X","ZZ_end"}
    req["queries"]=[q for q in req["queries"] if q["id"] in wanted]
    result=calculate(req)
    if result.get("status")!="completed" or result.get("evidence_class")!="LOCAL_IDEAL_CALCULATION" or result.get("hardware_job_id") is not None or result.get("request_sha256")!=sha(validate(req)[1]):raise ValueError("native provenance")
    out={}
    for a in result["answers"]:
        if a.get("status")!="completed" or a.get("algebraically_exact") is not True or a.get("id") in out:raise ValueError("nonexact or repeated")
        val=a["value"]["exact"]
        if val["basis"]!=REAL_BASIS or len(val["coefficients"])!=4:raise ValueError("basis")
        x,y,z,w=map(Fraction,val["coefficients"])
        if z or w:raise ValueError("complex expectation")
        out[a["id"]]=exact(x,y)
    if out!={"X_all":exact(1),"Y0X":exact(),"ZZ_end":exact()}:raise ValueError("analytic mismatch")
    return out,{"request_sha256":result["request_sha256"],"circuit_sha256":result["circuit_sha256"],"answer_sha256":sha(out)}

def run():
    rows=[]
    for n in (2,2056):
        ghz,g=native_signature(n,0)
        prod,p=product_signature(n)
        selected={k:ghz[k] for k in prod}
        if selected!={"X_all":exact(1),"Y0X":exact(),"ZZ_end":exact(1)}:raise ValueError("GHZ analytic mismatch")
        rows.append({"width":n,"GHZ_plus":selected,"product_plus":prod,"ghz_native":g,"product_native":p,
                     "phase_readout_collision":selected["X_all"]==prod["X_all"] and selected["Y0X"]==prod["Y0X"],
                     "separating_readout":"ZZ_end","separation_verified":selected["ZZ_end"]!=prod["ZZ_end"]})
    b={"evidence_class":"LOCAL_IDEAL_CALCULATION","hardware_job_id":None,"scope":"two declared candidate preparations at two widths","experiments":rows}
    return dict(b,sha256=sha(b))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--verify");a=p.parse_args();r=run()
    if a.verify:
        ok=sha(json.loads(Path(a.verify).read_text()))==sha(r);print("PASS" if ok else "FAIL");raise SystemExit(0 if ok else 1)
    print(json.dumps(r,indent=2,sort_keys=True))
