"""Sustained, self-supervised learning of complementary quantum readouts.

Training uses only two observed count pairs (evidence and later outcomes).
A frozen conditional table is pooled over the eight signed axis permutations.
Matched unpooled learning and model-based classical estimators see identical data.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import time
import numpy as np
from native_relational_qc import cross_domain_transfer as tr
from native_relational_qc.relational_quantum_calculator import native_signature

HERE = Path(__file__).resolve().parent
MANIFEST = HERE / 'extended_learning_manifest.json'
NAMES = ('frequency', 'jeffreys', 'ideal_bayes', 'training_family_bayes',
         'unpooled_learning', 'relation_learning')
D = 1 << 32
S = 1_000_000


def load_protocol():
    cfg = json.loads(MANIFEST.read_text())
    if np.__version__ != cfg['numpy_version']:
        raise RuntimeError('pin NumPy to '+cfg['numpy_version'])
    return cfg


def native(widths):
    tables, records = {}, []
    for w in widths:
        v=[]
        for j in range(8):
            sig, rec = native_signature(w,j)
            v.append([tr.probability_cutoff(sig[q], '1') for q in ('X_all','Y0X')])
            records.append(dict(width=w,phase=j,signature=sig,**rec))
        tables[w] = np.array(v,dtype=np.int64)
    return tables, records


def source_p(table, phase, a, b):
    # Exact integer map of pinned 32-bit probability thresholds. Quantization
    # is part of the simulator; no floating physical probability is asserted.
    return D//2 + (table[phase]-D//2)*np.column_stack((a,b))//32


def episode_batch(rng, table, count, n, scenario, factors, m):
    phase=rng.integers(0,8,size=count)
    if scenario=='train':
        a=rng.choice(factors,size=count); b=a
    elif scenario=='ideal':
        a=b=np.full(count,32)
    elif scenario=='unseen_symmetric':
        a=b=rng.choice(np.arange(1,32,2),size=count)
    elif scenario in ('unseen_asymmetric','unseen_readout_bias'):
        a=rng.choice(np.arange(7,30,2),size=count)
        b=rng.choice(np.arange(3,24,2),size=count)
    elif scenario=='unseen_phase_mixture':
        a=b=rng.choice(np.arange(13,32,2),size=count)
    else:
        raise ValueError('unknown scenario')
    p=source_p(table,phase,a,b)
    if scenario=='unseen_readout_bias':
        # Affine asymmetric readout perturbation: 3/4 of p + odd offset/32.
        bias=rng.choice(np.array([1,3,5,7]),size=(count,2))
        p=p*3//4+bias*(D//32)
    if scenario=='unseen_phase_mixture':
        second=(phase+rng.choice([1,2,3,5,6,7],size=count))%8
        p=(p*3+source_p(table,second,a,b))//4
    if not np.all((p>=0)&(p<=D)):
        raise ValueError('invalid simulated probabilities')
    # Retain only observed counts for training; hidden p is evaluation-only.
    return rng.binomial(n,p/D),rng.binomial(m,p/D),p


def empty(cfg):
    return {n:np.zeros((n+1,n+1,3),dtype=np.int64) for n in cfg['evidence_sizes_per_axis']}


def train_batch(state,i,cfg,table):
    sizes=cfg['evidence_sizes_per_axis'];n=sizes[i%len(sizes)]
    rng=np.random.default_rng(np.random.SeedSequence([cfg['training_seed'],i]))
    k,y,_=episode_batch(rng,table,cfg['batch_episodes'],n,'train',cfg['training_contrast_numerators_over_32'],cfg['shots_per_axis_later'])
    ids=k[:,0]*(n+1)+k[:,1]
    for j,value in enumerate((None,y[:,0],y[:,1])):
        state[n][:,:,j]+=np.bincount(ids,weights=value,minlength=(n+1)**2).astype(np.int64).reshape(n+1,n+1)


def pool(a,m):
    # Same observed episode contributes under each complementary axis relabeling.
    # All transforms are applied to count sums, not hidden labels/probabilities.
    out=np.zeros_like(a)
    for swap in (False,True):
        b=a.transpose(1,0,2)[:,:,[0,2,1]] if swap else a
        for fx in (False,True):
            for fy in (False,True):
                c=b[::-1 if fx else 1,::-1 if fy else 1,:].copy()
                if fx:c[:,:,1]=m*c[:,:,0]-c[:,:,1]
                if fy:c[:,:,2]=m*c[:,:,0]-c[:,:,2]
                out+=c
    return out


def quantize(p):
    return np.rint(np.clip(p,0,1)*S).astype(np.int64)


def lookup(a,k,n,m,prior):
    rows=a[k[:,0],k[:,1]]
    # Same classical Jeffreys fallback for both learned tables; prior is measured
    # in episodes. Pooling includes eight transforms so rescale prior by eight.
    p=(rows[:,1:]+prior*m*(k+0.5)/(n+1))/(m*(rows[:,0:1]+prior))
    return quantize(p)


def bayes_table(n,probs):
    x=np.arange(n+1)
    q=probs/D
    likelihood=q[None,:,:]**x[:,None,None]*(1-q[None,:,:])**(n-x[:,None,None])
    # P(kx,ky|p), with binomial coefficients cancelling in posterior ratio.
    weights=likelihood[:,:,0][:,None,:]*likelihood[:,:,1][None,:,:]
    denom=weights.sum(axis=-1)
    predicted=np.empty((n+1,n+1,2),dtype=np.float64)
    for j in range(2):
        numerator=(weights*q[:,j]).sum(axis=-1)
        predicted[:,:,j]=np.divide(numerator,denom,out=np.full_like(denom,0.5),where=denom>0)
    return quantize(predicted)


def baselines(table,n,factors):
    phases=np.arange(8); allp=np.concatenate([source_p(table,phases,np.full(8,f),np.full(8,f)) for f in factors])
    return bayes_table(n,table),bayes_table(n,allp)


def score(state,cfg,tables,scenario_set,seed,per_size):
    m=cfg['shots_per_axis_later'];prior=cfg['prior_pseudocount'];factors=cfg['training_contrast_numerators_over_32']
    rng=np.random.default_rng(seed);out={}
    native_table=next(iter(tables.values()))
    cache={n:(*baselines(native_table,n,factors),pool(a,m)) for n,a in state.items()}
    for scenario in scenario_set:
        stat={name:{'brier_numerator':0,'calibration_squared_numerator':0} for name in NAMES}
        rows=0
        for n,a in state.items():
            ideal,mixed,sym=cache[n]
            # For each scenario use each actual pinned width; widths are not inputs.
            for table in tables.values():
                k,y,p=episode_batch(rng,table,per_size,n,scenario,factors,m)
                preds=(quantize(k/n),quantize((k+0.5)/(n+1)),ideal[k[:,0],k[:,1]],mixed[k[:,0],k[:,1]],
                       lookup(a,k,n,m,prior),lookup(sym,k,n,m,prior*8))
                for name,v in zip(NAMES,preds,strict=True):
                    stat[name]['brier_numerator']+=int(np.sum(y*(S-v)**2+(m-y)*v**2,dtype=np.int64))
                    # Quantized reference probabilities; avoid overflowing int64.
                    ref=quantize(p/D)
                    stat[name]['calibration_squared_numerator']+=int(np.sum((v-ref)**2,dtype=np.int64))
                rows+=len(k)
        out[scenario]={'episodes':rows,'later_bits':rows*2*m,'brier_denominator':rows*2*m*S*S,
                       'calibration_denominator':rows*2*S*S,'predictions':stat}
    return out


def model_object(state):
    return {str(n):a.tolist() for n,a in state.items()}


def state_from(obj,cfg,batches):
    template=empty(cfg); sizes=cfg['evidence_sizes_per_axis']
    if set(obj)!=set(map(str,sizes)):
        raise ValueError('bad state keys')
    for i,(n,arr) in enumerate(template.items()):
        a=np.asarray(obj[str(n)])
        count=max(0,(batches+len(sizes)-1-i)//len(sizes))*cfg['batch_episodes']
        if (a.dtype.kind not in 'iu' or a.shape!=arr.shape or np.any(a<0) or
            np.any(a[:,:,1:]>cfg['shots_per_axis_later']*a[:,:,0:1]) or int(a[:,:,0].sum())!=count):
            raise ValueError('invalid training sufficient statistics')
        template[n]=a.astype(np.int64)
    return template


def write(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix(path.suffix+'.tmp');tmp.write_text(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n');os.replace(tmp,path)


def dependency_hashes():
    prev=json.loads(tr.MANIFEST.read_text())
    return {name:tr.sha(HERE/name) for name in sorted(set(prev['native_source_sha256'])|{'extended_learning.py','extended_learning_manifest.json','cross_domain_transfer.py'})}


def certificate(cfg,state,batches,checkpoints,mode,elapsed,train_records,eval_tables,eval_records):
    model=model_object(state)
    obj={'schema':cfg['schema'],'mode':mode,'hardware_job_id':None,'dependencies':dependency_hashes(),
         'numpy_version':np.__version__,'batches':batches,'training_episodes':batches*cfg['batch_episodes'],
         'elapsed_wall_seconds':elapsed,'checkpoints':checkpoints,'model_sha256':tr.digest(model),
         'training_native_records':train_records,'evaluation_native_records':eval_records,
         'evaluation_seed':cfg['evaluation_seed'] if mode=='sustained' else cfg['smoke_evaluation_seed'],
         'unseen':score(state,cfg,eval_tables,cfg['evaluation_scenarios'],cfg['evaluation_seed'] if mode=='sustained' else cfg['smoke_evaluation_seed'],cfg['evaluation_per_size'])}
    obj['certificate_sha256']=tr.digest(obj)
    return obj,model


def train(out,seconds,batch_limit):
    cfg=load_protocol();mode='sustained' if batch_limit is None and seconds==cfg['duration_seconds'] else 'smoke'
    if batch_limit is None and seconds!=cfg['duration_seconds']:
        raise ValueError('sustained duration must match the pinned manifest')
    if out.exists() and any(out.iterdir()):raise ValueError('output must be empty')
    tables,records=native([cfg['training_width']]);table=tables[cfg['training_width']]
    state=empty(cfg);i=0;start=time.monotonic();next_checkpoint=0;checkpoints=[]
    while True:
        train_batch(state,i,cfg,table);i+=1
        elapsed=int(time.monotonic()-start)
        done=(i>=batch_limit) if batch_limit is not None else elapsed>=seconds
        if elapsed>=next_checkpoint or done:
            model=model_object(state)
            ck={'batches':i,'elapsed_wall_seconds':elapsed,'model_sha256':tr.digest(model),
                'development':score(state,cfg,tables,['train'],cfg['development_seed'],cfg['development_per_size'])}
            checkpoints.append(ck);write(out/'checkpoint_model.json',model);write(out/'checkpoints.json',checkpoints)
            print(f'checkpoint batches={i} elapsed={elapsed}s state={ck["model_sha256"]}',flush=True)
            next_checkpoint=elapsed+cfg['checkpoint_seconds']
        if done:break
    # Freeze model before invoking native held-out widths and unseen test stream.
    frozen_hash=tr.digest(model_object(state));eval_tables,eval_records=native(cfg['evaluation_widths'])
    cert,model=certificate(cfg,state,i,checkpoints,mode,elapsed,records,eval_tables,eval_records)
    if frozen_hash!=cert['model_sha256']:raise ValueError('model changed in evaluation')
    write(out/'model.json',model);write(out/'certificate.json',cert)
    print('training complete',cert['certificate_sha256'],flush=True)


def verify(out,full=False):
    cfg=load_protocol();cert=json.loads((out/'certificate.json').read_text());model=json.loads((out/'model.json').read_text())
    b=cert['batches'];mode=cert['mode'];elapsed=cert['elapsed_wall_seconds'];checkpoints=cert['checkpoints']
    if (type(b) is not int or b<=0 or type(elapsed) is not int or elapsed<0 or mode not in ('smoke','sustained') or
        mode=='sustained' and elapsed<cfg['duration_seconds'] or cert['model_sha256']!=tr.digest(model) or
        cert['certificate_sha256']!=tr.digest({k:v for k,v in cert.items() if k!='certificate_sha256'})):
        raise ValueError('bad certificate envelope')
    if (not checkpoints or checkpoints[-1]['batches']!=b or checkpoints[-1]['model_sha256']!=cert['model_sha256'] or
        checkpoints[-1]['elapsed_wall_seconds']!=elapsed or any(a['batches']>=c['batches'] or a['elapsed_wall_seconds']>c['elapsed_wall_seconds'] for a,c in zip(checkpoints,checkpoints[1:]))):
        raise ValueError('bad checkpoint sequence')
    state=state_from(model,cfg,b);tables,traces=native([cfg['training_width']]);eval_tables,eval_traces=native(cfg['evaluation_widths'])
    if any(not np.array_equal(next(iter(tables.values())),v) for v in eval_tables.values()):raise ValueError('native family mismatch')
    expected,_=certificate(cfg,state,b,checkpoints,mode,elapsed,traces,eval_tables,eval_traces)
    if tr.canonical(expected)!=tr.canonical(cert):raise ValueError('frozen evaluation replay mismatch')
    if full:
        replay=empty(cfg);cp={c['batches']:c for c in checkpoints};table=tables[cfg['training_width']]
        for i in range(b):
            train_batch(replay,i,cfg,table)
            if i+1 in cp:
                c=cp[i+1]
                if (tr.digest(model_object(replay))!=c['model_sha256'] or
                    score(replay,cfg,tables,['train'],cfg['development_seed'],cfg['development_per_size'])!=c['development']):
                    raise ValueError('training checkpoint replay mismatch')
    print('PASS', 'full training and evaluation' if full else 'frozen evaluation',cert['certificate_sha256'])
    return cert


def report(cert):
    if cert['mode']!='sustained':raise ValueError('smoke evidence cannot publish sustained results')
    lines=['## Sustained quantum-calculator self-learning — completed', '',
           f"**{cert['elapsed_wall_seconds']/3600:.2f} hours; {cert['training_episodes']:,} training episodes; {len(cert['checkpoints'])} checkpoint records.**",
           'Frozen evaluation on five independently seeded simulated quantum-observation scenarios (lower Brier loss is better).', '',
           '| Scenario | Episodes | Frequency | Jeffreys | Ideal Bayes | Training-family Bayes | Matched unpooled learner | Relation learner |',
           '|---|---:|---:|---:|---:|---:|---:|---:|']
    for name,s in cert['unseen'].items():
        values=[s['predictions'][k]['brier_numerator']/s['brier_denominator'] for k in NAMES]
        lines.append('| '+name.replace('_',' ')+' | '+f"{s['episodes']:,}"+' | '+' | '.join(f'{v:.6f}' for v in values)+' |')
    lines+=['','The relation learner pools complementary X/Y observations; the unpooled learner trains on the same samples. The Bayes comparators use the declared native family (ideal or training contrast prior). Results are simulated prediction errors, not physical-device performance or quantum speedup.', '',
            '[Methods and replay](native_relational_qc/EXTENDED_LEARNING.md) · [Python certificate](native_relational_qc/extended_learning_result/certificate.json) · [Frozen model](native_relational_qc/extended_learning_result/model.json).',
            f"Certificate SHA-256: `{cert['certificate_sha256']}`."]
    return '\n'.join(lines)+'\n'


def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='command',required=True)
    t=sub.add_parser('train');t.add_argument('--out',type=Path,required=True);t.add_argument('--seconds',type=int,default=7200);t.add_argument('--smoke-batches',type=int)
    v=sub.add_parser('verify');v.add_argument('--out',type=Path,required=True);v.add_argument('--full',action='store_true')
    r=sub.add_parser('publish');r.add_argument('--out',type=Path,required=True);r.add_argument('--readme',type=Path,required=True)
    a=p.parse_args()
    if a.command=='train':
        if a.smoke_batches is not None and a.smoke_batches<=0:raise ValueError('positive smoke batch count required')
        train(a.out,a.seconds,a.smoke_batches)
    elif a.command=='verify':verify(a.out,a.full)
    else:
        cert=verify(a.out);txt=a.readme.read_text();start='<!-- SUSTAINED_QUANTUM_LEARNING:START -->';end='<!-- SUSTAINED_QUANTUM_LEARNING:END -->'
        if txt.count(start)!=1 or txt.count(end)!=1:raise ValueError('missing unique README markers')
        before,rest=txt.split(start);_,after=rest.split(end);a.readme.write_text(before+start+'\n'+report(cert)+end+after)


if __name__=='__main__':main()
