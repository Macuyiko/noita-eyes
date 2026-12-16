import hashlib
import importlib.util
import itertools
import json
import subprocess
import sys
import time
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
spec=importlib.util.spec_from_file_location('joint_resync_helpers',ROOT/'experiments/naugam_joint_resync/run.py')
B=importlib.util.module_from_spec(spec); spec.loader.exec_module(B)
B.HERE=HERE
P,D,S,K=83,33,8,41
digest=B.digest; save=B.save

def factor_heads(positions,kind):
    a,b,c,d=positions
    if kind==0: pairs=[(a,b),(c,d)]; reads=[a,a+8,c+16,c+24]
    elif kind==1: pairs=[(a,c),(b,d)]; reads=[a,b+8,a+16,b+24]
    else: pairs=[(a,d),(b,c)]; reads=[a,b+8,b+16,a+24]
    if any((x+33)%83!=y for x,y in pairs): return None
    return tuple(x%83 for x in reads)

def preflight():
    library=B.library(); expected=set()
    for hh in library:
        ct,after=B.emit(list(range(83)),hh)
        if len(set(ct))==4: expected.add(hh)
    actual=set(); cases=0
    for kind in range(3):
        for x,y in itertools.product(range(83),repeat=2):
            positions=([x,(x+33)%83,y,(y+33)%83] if kind==0 else
                       [x,y,(x+33)%83,(y+33)%83] if kind==1 else
                       [x,y,(y+33)%83,(x+33)%83])
            if len(set(positions))!=4: continue
            hh=factor_heads(positions,kind); assert hh is not None
            ct,after=B.emit(list(range(83)),hh)
            assert ct==positions and after==[(i-32)%83 for i in range(83)]
            cases+=1
            if max(hh)<41: actual.add(hh)
    assert actual==expected
    return dict(geometric_cases=cases,distinct_output_identity_words=len(actual),all_identity_words=len(library))

def model(rows,lib):
    from ortools.sat.python import cp_model
    m=cp_model.CpModel(); labels=sorted(set(itertools.chain.from_iterable(rows)))
    initial={c:m.new_int_var(0,82,f'root_{c}') for c in labels}
    m.add_all_different(list(initial.values())); heads=[[],[]]; serial=0
    def plus(x,amount,name):
        y=m.new_int_var(0,82,name); m.add_modulo_equality(y,x+amount,83); return y
    def rotate(state):
        nonlocal serial
        nxt={c:plus(x,32,f'rot_{serial}_{c}') for c,x in state.items()}; serial+=1; return nxt
    def path(state,ct):
        nonlocal serial
        hh=[]
        for eye in ct:
            h=state[eye]; m.add(h<41); hh.append(h)
            partner=plus(h,33,f'partner_{serial}'); nxt={}
            for c,x in state.items():
                if c==eye: base=partner
                else:
                    touch=m.new_bool_var(f'touch_{serial}_{c}')
                    m.add(x==partner).only_enforce_if(touch)
                    m.add(x!=partner).only_enforce_if(touch.Not())
                    base=m.new_int_var(0,82,f'base_{serial}_{c}')
                    m.add(base==h).only_enforce_if(touch)
                    m.add(base==x).only_enforce_if(touch.Not())
                nxt[c]=plus(base,8,f'pos_{serial}_{c}')
            state=nxt; serial+=1
        return state,hh
    def macro(state,ct):
        nonlocal serial
        assert len(ct)==len(set(ct))==4
        x=[state[c] for c in ct]
        pairings=[[(0,1),(2,3)],[(0,2),(1,3)],[(0,3),(1,2)]]
        reads=[[(0,0),(0,8),(2,16),(2,24)],
               [(0,0),(1,8),(0,16),(1,24)],
               [(0,0),(1,8),(1,16),(0,24)]]
        choices=[m.new_bool_var(f'case_{serial}_{i}') for i in range(3)]
        m.add_exactly_one(choices)
        hh=[m.new_int_var(0,40,f'head_{serial}_{j}') for j in range(4)]
        for kind,q in enumerate(choices):
            for a,b in pairings[kind]:
                y=plus(x[a],33,f'neighbor_{serial}_{kind}_{a}')
                m.add(y==x[b]).only_enforce_if(q)
            for j,(a,amount) in enumerate(reads[kind]):
                y=x[a] if amount==0 else plus(x[a],amount,f'read_{serial}_{kind}_{j}')
                m.add(hh[j]==y).only_enforce_if(q)
        serial+=1
        return hh
    state,hh=path(initial,rows[0][:24])
    for h in heads: h.extend(hh)
    for j in range(2): heads[j].extend(macro(state,rows[j][24:28]))
    state=rotate(state); state,hh=path(state,rows[0][28:32])
    for h in heads: h.extend(hh)
    for j in range(2): heads[j].extend(macro(state,rows[j][32:36]))
    state=rotate(state); state,hh=path(state,rows[0][36:49])
    for h in heads: h.extend(hh)
    return m,initial,heads

B.model=model

def call(name,rows,budget):
    save(name+'.input.json',dict(rows=rows,budget=budget)); started=time.monotonic()
    with (HERE/(name+'.log')).open('w') as log:
        proc=subprocess.Popen([sys.executable,'-B',__file__,'worker',name],stdout=log,stderr=subprocess.STDOUT)
        guard=False
        try: code=proc.wait(timeout=budget+30)
        except subprocess.TimeoutExpired: guard=True; proc.kill(); code=proc.wait()
    receipt=dict(returncode=code,external_seconds=time.monotonic()-started,external_guard=guard,pid=proc.pid)
    save(name+'.receipt.json',receipt)
    result=json.loads((HERE/(name+'.json')).read_bytes()) if (HERE/(name+'.json')).exists() else dict(status='EXTERNAL_GUARD' if guard else 'ERROR')
    print(name,result['status'],round(receipt['external_seconds'],3),flush=True)
    return result

def main():
    corpus=ROOT/'data/corpus.json'; c=json.loads(corpus.read_bytes()); raw=[c['full'][n] for n in c['names']]
    assert sum(map(len,raw))==1036
    assert hashlib.sha256(corpus.read_bytes()).hexdigest()=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    pre=preflight(); save('preflight.json',pre); print('PREFLIGHT',pre,flush=True)
    srcpath=ROOT/'experiments/naugam_joint_resync/sources.json'
    sources=json.loads(srcpath.read_bytes()); results=[]
    for j,src in enumerate(sources):
        assert B.validate(src['rows'],src['key'],src['inputs'])
        r=call('source'+str(j),src['rows'],60); results.append(r)
        if not r.get('physical_replay'): break
    target=None
    if len(results)==2 and all(x.get('physical_replay') for x in results):
        target=call('actual',[r[1:50] for r in raw[:2]],120)
        if target.get('physical_replay'):
            save('extension.json',dict(key_hash=target['key_hash'],results=B.extension(raw[:2],target['key'])))
    save('result.json',dict(preflight=pre,controls=results,target=target,
        hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
                for p in [corpus,srcpath,HERE/'PLAN.md',HERE/'run.py',Path(B.__file__)]}))

if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='worker': B.worker(sys.argv[2])
    else: main()
