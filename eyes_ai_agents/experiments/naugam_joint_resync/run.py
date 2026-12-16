import hashlib
import itertools
import json
import random
import subprocess
import sys
import time
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
P,D,S,K=83,33,8,41

def digest(x): return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def save(name,x): (HERE/name).write_text(json.dumps(x,indent=2)+'\n')

def library(p=P,d=D,s=S,k=K):
    result=set()
    for x,y in itertools.product(range(p),repeat=2):
        edges=[(x,x,y,y),(x,y,y,x)]
        if (x-y)%p not in (0,d,(-d)%p): edges.append((x,y,x,y))
        for word in edges:
            heads=tuple((v+t*s)%p for t,v in enumerate(word))
            if max(heads)<k: result.add(heads)
    return sorted(result)

def emit(deck,heads,p=P,d=D,s=S):
    deck=deck[:]; out=[]
    for h in heads:
        out.append(deck[h]); j=(h+d)%p; deck[h],deck[j]=deck[j],deck[h]
        deck=[deck[(i-s)%p] for i in range(p)]
    return out,deck

def source(seed,lib):
    rng=random.Random(seed); key=rng.sample(range(P),P)
    prefix=[rng.randrange(K) for _ in range(24)]
    bridge=[rng.randrange(K) for _ in range(4)]
    tail=[rng.randrange(K) for _ in range(13)]
    resets=[list(rng.choice(lib)) for _ in range(4)]
    heads=[prefix+resets[0]+bridge+resets[2]+tail,
           prefix+resets[1]+bridge+resets[3]+tail]
    rows=[emit(key,h)[0] for h in heads]
    assert rows[0][:24]==rows[1][:24] and rows[0][28:32]==rows[1][28:32] and rows[0][36:]==rows[1][36:]
    return dict(seed=seed,key=key,key_hash=digest(key),inputs=heads,rows=rows)

def preflight(lib):
    assert len(lib)==2241
    for word in lib:
        _,after=emit(list(range(P)),word)
        assert after==[ (i-4*S)%P for i in range(P)]
    tiny=[]
    for p,d,s,k in [(5,1,1,2),(7,2,1,3)]:
        expected=set(library(p,d,s,k)); actual=set()
        for word in itertools.product(range(k),repeat=4):
            _,deck=emit(list(range(p)),word,p,d,s)
            if deck==[(i-4*s)%p for i in range(p)]: actual.add(word)
        assert expected==actual
        tiny.append(dict(param=[p,d,s,k],words=k**4,identities=len(actual)))
    return dict(full_identity_words=len(lib),tiny=tiny)

def model(rows,lib):
    from ortools.sat.python import cp_model
    m=cp_model.CpModel(); labels=sorted(set(itertools.chain.from_iterable(rows)))
    initial={c:m.new_int_var(0,P-1,f'root_{c}') for c in labels}
    m.add_all_different(list(initial.values())); heads=[[],[]]; serial=0
    def rotate(state,amount):
        nonlocal serial
        result={}
        for c,x in state.items():
            y=m.new_int_var(0,P-1,f'rot_{serial}_{c}')
            m.add_modulo_equality(y,x+amount,P); result[c]=y
        serial+=1
        return result
    def path(state,ct):
        nonlocal serial
        hs=[]
        for eye in ct:
            h=state[eye]; m.add(h<K); hs.append(h)
            partner=m.new_int_var(0,P-1,f'partner_{serial}')
            m.add_modulo_equality(partner,h+D,P)
            nxt={}
            for c,x in state.items():
                if c==eye:
                    base=partner
                else:
                    touch=m.new_bool_var(f'touch_{serial}_{c}')
                    m.add(x==partner).only_enforce_if(touch)
                    m.add(x!=partner).only_enforce_if(touch.Not())
                    base=m.new_int_var(0,P-1,f'base_{serial}_{c}')
                    m.add(base==h).only_enforce_if(touch)
                    m.add(base==x).only_enforce_if(touch.Not())
                y=m.new_int_var(0,P-1,f'pos_{serial}_{c}')
                m.add_modulo_equality(y,base+S,P); nxt[c]=y
            state=nxt; serial+=1
        return state,hs
    state,hs=path(initial,rows[0][:24])
    for h in heads: h.extend(hs)
    for j in range(2):
        _,hs=path(state,rows[j][24:28]); m.add_allowed_assignments(hs,lib); heads[j].extend(hs)
    state=rotate(state,4*S)
    state,hs=path(state,rows[0][28:32])
    for h in heads: h.extend(hs)
    for j in range(2):
        _,hs=path(state,rows[j][32:36]); m.add_allowed_assignments(hs,lib); heads[j].extend(hs)
    state=rotate(state,4*S)
    state,hs=path(state,rows[0][36:49])
    for h in heads: h.extend(hs)
    return m,initial,heads

def validate(rows,key,heads):
    assert sorted(key)==list(range(P))
    assert all(emit(key,h)[0]==row for row,h in zip(rows,heads))
    states=[]
    for row,hh in zip(rows,heads):
        deck=key[:]; trace=[deck]
        for c,h in zip(row,hh):
            assert deck[h]==c and h<K
            _,deck=emit(deck,[h]); trace.append(deck)
        states.append(trace)
        for a,b in [(24,28),(32,36)]:
            assert trace[b]==[trace[a][(i-4*S)%P] for i in range(P)]
    for t in [24,28,32,36,49]: assert states[0][t]==states[1][t]
    return True

def worker(job):
    import ortools
    from ortools.sat.python import cp_model
    inp=json.loads((HERE/(job+'.input.json')).read_bytes()); lib=library()
    t=time.monotonic(); m,root,heads=model(inp['rows'],lib)
    built=time.monotonic()-t
    # Known controls are checked with literal physics, never supplied as solver hints.
    validation=m.validate(); assert not validation,validation
    (HERE/(job+'.model.txt')).write_text(str(m.model_stats()))
    solver=cp_model.CpSolver(); solver.parameters.num_search_workers=16
    solver.parameters.max_time_in_seconds=inp['budget']
    solver.parameters.log_search_progress=True
    started=time.monotonic(); status=solver.solve(m); elapsed=time.monotonic()-started
    result=dict(status=solver.status_name(status),build_seconds=built,
        solve_seconds=elapsed,workers=16,budget=inp['budget'],ortools=ortools.__version__,
        input_hash=digest(inp['rows']),model_stats=m.model_stats(),response=solver.response_stats())
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        key=[None]*P
        for c,x in root.items(): key[solver.value(x)]=c
        missing=iter(c for c in range(P) if c not in root)
        for i,c in enumerate(key):
            if c is None: key[i]=next(missing)
        hh=[[solver.value(x) for x in row] for row in heads]
        assert validate(inp['rows'],key,hh)
        result.update(key=key,key_hash=digest(key),inputs=hh,physical_replay=True)
    save(job+'.json',result)

def call(name,rows,budget):
    save(name+'.input.json',dict(rows=rows,budget=budget))
    log=(HERE/(name+'.log')).open('w')
    t=time.monotonic(); proc=subprocess.Popen([sys.executable,'-B',__file__,'worker',name],stdout=log,stderr=subprocess.STDOUT)
    guard=False
    try: code=proc.wait(timeout=budget+30)
    except subprocess.TimeoutExpired:
        guard=True; proc.kill(); code=proc.wait()
    log.close()
    receipt=dict(returncode=code,external_seconds=time.monotonic()-t,external_guard=guard,pid=proc.pid)
    save(name+'.receipt.json',receipt)
    if not (HERE/(name+'.json')).exists():
        result=dict(status='EXTERNAL_GUARD' if guard else 'WORKER_ERROR',receipt=receipt)
    else: result=json.loads((HERE/(name+'.json')).read_bytes())
    print(name,result['status'],round(receipt['external_seconds'],3),flush=True)
    return result

def extension(rows,key):
    output=[]
    for row in rows:
        deck=key[:]; heads=[]; first=None
        for raw,c in enumerate(row[1:],1):
            h=deck.index(c)
            if h>=K: first=dict(raw=raw,output=c,head=h); break
            heads.append(h); _,deck=emit(deck,[h])
        output.append(dict(first_illegal=first,legal_cells=len(heads),total_payload=len(row)-1))
    return output

def main():
    corpus=ROOT/'data/corpus.json'; c=json.loads(corpus.read_bytes())
    assert hashlib.sha256(corpus.read_bytes()).hexdigest()=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    raw=[c['full'][n] for n in c['names']]; assert sum(map(len,raw))==1036
    rows=[raw[i][1:50] for i in [0,1]]
    assert rows[0][:24]==rows[1][:24] and rows[0][28:32]==rows[1][28:32] and rows[0][36:]==rows[1][36:]
    lib=library(); pre=preflight(lib); controls=[source(seed,lib) for seed in [833000,833001]]
    for src in controls: assert validate(src['rows'],src['key'],src['inputs'])
    save('sources.json',controls); save('preflight.json',pre)
    results=[]
    for j,src in enumerate(controls):
        r=call('source'+str(j),src['rows'],60); results.append(r)
        if not r.get('physical_replay'): break
    target=None
    if len(results)==2 and all(r.get('physical_replay') for r in results):
        target=call('actual',rows,120)
        if target.get('physical_replay'):
            save('extension.json',dict(key_hash=target['key_hash'],results=extension(raw[:2],target['key'])))
    save('result.json',dict(preflight=pre,controls=results,target=target,
        hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
                for p in [corpus,HERE/'PLAN.md',HERE/'run.py',HERE/'sources.json']}))

if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='worker': worker(sys.argv[2])
    else: main()
