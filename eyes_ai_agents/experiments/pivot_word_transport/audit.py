import hashlib
import importlib.util
import itertools
import json
import random
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
A=load(ROOT/'experiments/pivot_unknown_chart/audit.py','independent_decoder')
B=load(ROOT/'experiments/pivot_head_canonical/audit.py','independent_signature')
C=load(ROOT/'experiments/pivot_canonical_recovery/audit.py','independent_scoring')
WORDS=[[2,39,2,74,32],[6,57,8,58,33],[6,68,7,71,34]]
TRAIN=[0,1,2,6,7,8]; RESERVE=[3,4,5]

def tied(decoded,words):
    if decoded is None: return False
    for a,s,b,t,l in words:
        for k in range(1,l):
            if decoded[a][s+k]!=decoded[b][t+k]: return False
    return True

def regenerate(saved):
    seed,n,u,cap=saved['seed'],saved['n'],saved['u'],saved['cap']; lengths=saved['lengths']; words=saved['words']
    pairs=list(itertools.combinations(range(n),2)); heads=list(itertools.combinations(range(1,n),2)); p,h=len(pairs),len(heads)
    rng=random.Random(seed); labels=rng.sample(range(p+u),p+u); deck=rng.sample(range(n),n)
    palette=sorted(rng.sample(range(h),cap-u)+list(range(h,h+u)))
    cells=[(a,b) for a,length in enumerate(lengths) for b in range(length)]; graph={c:set() for c in cells}
    for a,s,b,t,l in words:
        for k in range(1,l):
            x,y=(a,s+k),(b,t+k); graph[x].add(y); graph[y].add(x)
    owner={}; components=[]
    for c in cells:
        if c in owner: continue
        todo=[c]; group=set()
        while todo:
            v=todo.pop()
            if v in group: continue
            group.add(v); todo.extend(graph[v]-group)
        for v in group: owner[v]=len(components)
        components.append(sorted(group))
    edges={k:set() for k in range(len(components))}
    for a,length in enumerate(lengths):
        for b in range(1,length):
            x,y=owner[a,b-1],owner[a,b]; edges[x].add(y); edges[y].add(x)
    chosen={}
    for k in range(len(components)):
        options=[]
        for v in palette:
            if v>=h and (k in edges[k] or any(chosen.get(j)==v for j in edges[k])): continue
            options.append(v)
        chosen[k]=rng.choice(options)
    inputs=[[chosen[owner[a,b]] for b in range(length)] for a,length in enumerate(lengths)]
    rows=[]
    for ops in inputs:
        positions=[deck.index(c) for c in range(n)]; row=[]
        for v in ops:
            if v>=h: row.append(labels[p+v-h]); continue
            i,j=heads[v]; x,y,z=positions.index(i),positions.index(j),positions.index(0)
            row.append(labels[pairs.index(tuple(sorted((x,y))))]); positions[x],positions[y],positions[z]=0,i,j
        rows.append(row)
    auxeyes=sorted(labels[p:]); chart=[]
    for eye in range(p+u):
        v=labels.index(eye)
        chart.append(p+auxeyes.index(eye) if v>=p else pairs.index(tuple(sorted(deck.index(c) for c in pairs[v]))))
    canonical=[[v if v<h else h+auxeyes.index(labels[p+v-h]) for v in rr] for rr in inputs]
    out=dict(seed=seed,n=n,u=u,cap=cap,lengths=lengths,words=words,labels=labels,physical_deck=deck,palette=palette,
             inputs=inputs,canonical_inputs=canonical,canonical_chart=chart,rows=rows,
             source_sha256=A.digest(rows),input_sha256=A.digest(canonical),key_sha256=A.digest(chart))
    assert saved==out and A.decode(rows,chart,n,u,cap)==canonical and tied(canonical,words)
    assert all(x!=y for rr in rows for x,y in zip(rr,rr[1:]))
    return out,len(components)

def transport(rows,key,n,u,cap,words,saved=None):
    decoded=A.decode(rows,key,n,u,cap); assert tied(decoded,words)
    pairs=list(itertools.combinations(range(n),2)); heads=list(itertools.combinations(range(1,n),2)); states=[]
    for ops in decoded:
        positions=list(range(n)); history=[]
        for v in ops:
            if v<len(heads):
                i,j=heads[v]; x,y,z=positions.index(i),positions.index(j),positions.index(0)
                positions[x],positions[y],positions[z]=0,i,j
            history.append(positions[:])
        states.append(history)
    out=[]; checks=0
    for a,s,b,t,l in words:
        left,right=states[a][s],states[b][t]; g=[right.index(left[c]) for c in range(n)]
        assert sorted(g)==list(range(n)); out.append(g)
        # Every physical update is a three-cycle or identity, and panels share
        # an initial deck. Their relative card permutation must therefore be even.
        assert sum(g[i]>g[j] for i in range(n) for j in range(i+1,n))%2==0
        for k in range(l):
            assert all(states[b][t+k][g[c]]==states[a][s+k][c] for c in range(n)); checks+=n
            if not k: continue
            x,y=rows[a][s+k],rows[b][t+k]; vx,vy=key[x],key[y]
            if vx>=len(pairs): assert x==y
            else: assert tuple(sorted(g[c] for c in pairs[vx]))==pairs[vy]
    if saved is not None: assert out==saved
    return checks

def oracle(rows,n,u,cap,words):
    p=n*(n-1)//2; checked=0
    for key in itertools.permutations(range(p+u)):
        if [v for v in key if v>=p]!=list(range(p,p+u)): continue
        checked+=1; decoded=A.decode(rows,key,n,u,cap)
        if tied(decoded,words): return dict(sat=True,charts_checked=checked,witness=list(key))
    return dict(sat=False,charts_checked=checked)

def check_fit(rows,r,n,u,cap,words):
    assert r['words']==words and r['train_sha256']==A.digest(rows) and r['hint_count']==0
    assert r['workers']==(16 if n==13 else 1) and r['seed']==655
    if r['status'] in ('OPTIMAL','FEASIBLE'):
        key=r['chart']; assert A.digest(key)==r['chart_freeze_sha256']
        assert A.decode(rows,key,n,u,cap)==r['train_decoded']
        assert len(C.required(key,r['train_decoded'],n))<=cap
        return transport(rows,key,n,u,cap,words,r['transports'])
    assert r['status'] in ('UNKNOWN','INFEASIBLE') and 'chart' not in r
    return 0

def full_decode(rows,r,n,u,cap,words):
    if 'chart' not in r: return None
    out=A.decode(rows,r['chart'],n,u,cap)
    return out if tied(out,words) and len(C.required(r['chart'],out,n))<=cap else None

def source_check():
    saved=json.loads((HERE/'source.json').read_bytes()); src,components=regenerate(saved['source'])
    assert src['seed']==655000 and src['words']==WORDS and src['lengths']==[99,103,118,102,137,124,119,120,114]
    normal=saved['known_normal_form']; decoded=A.decode(src['rows'],normal['chart'],13,5,37)
    assert decoded==[[normal['code_map'][v] for v in rr] for rr in src['canonical_inputs']]
    assert B.passes(normal['chart'],normal['palette'],13) and len(normal['palette'])<=37
    checks=transport(src['rows'],normal['chart'],13,5,37,WORDS)
    return src,dict(source_cells=1036,input_components=components,transport_card_checks=checks,
                    train_eye_coverage=len({x for p in TRAIN for x in src['rows'][p]}),
                    train_input_coverage=len({x for p in TRAIN for x in src['canonical_inputs'][p]}),
                    relative_transports_even=True)

def main():
    src,counts=source_check()
    if '--source-only' in sys.argv:
        print(json.dumps(dict(status='PASS',**counts))); return
    receipt=json.loads((HERE/'result.json').read_bytes())
    for path,h in receipt['hashes'].items(): assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==h
    tiny=json.loads((HERE/'preflight.json').read_bytes()); charts=checks=0
    for c in tiny:
        expected=oracle(c['rows'],c['n'],c['u'],c['cap'],c['words']); assert expected==c['oracle']; charts+=expected['charts_checked']
        checks+=check_fit(c['rows'],c['result'],c['n'],c['u'],c['cap'],c['words'])
        assert ('chart' in c['result'])==expected['sat']
    local={p:i for i,p in enumerate(TRAIN)}; words=[[local[a],s,local[b],t,l] for a,s,b,t,l in WORDS]
    control=json.loads((HERE/'control.json').read_bytes()); r=control['result']; assert r['status']!='INFEASIBLE'
    checks+=check_fit([src['rows'][p] for p in TRAIN],r,13,5,37,words)
    alignment=C.align(r['train_decoded'],[src['canonical_inputs'][p] for p in TRAIN]) if 'chart' in r else None
    assert (None if alignment is None else [list(x) for x in alignment])==control['alignment_pairs']
    assert A.digest(alignment)==control['alignment_freeze_sha256']
    decoded=full_decode(src['rows'],r,13,5,37,WORDS); assert decoded==control['full_decoded']; aligned=None
    if decoded is not None and alignment is not None:
        mapping=dict(alignment)
        if all(v in mapping for p in RESERVE for v in decoded[p]): aligned=[[mapping[v] for v in decoded[p]] for p in RESERVE]
    assert aligned==control['aligned_reserve']; gate=aligned==[src['canonical_inputs'][p] for p in RESERVE]
    assert gate==control['gate_pass']==receipt['gate_pass']==receipt['actual_admitted']
    target_status=None
    if gate:
        full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; raw=[full[n] for n in A.NAMES]; assert sum(map(len,raw))==1036
        target=json.loads((HERE/'target.json').read_bytes()); tr=target['result']; target_status=tr['status']
        checks+=check_fit([raw[p] for p in TRAIN],tr,13,5,37,words)
        assert target['retrospective'] and full_decode(raw,tr,13,5,37,WORDS)==target['full_decoded']
    report=dict(status='PASS',**counts,tiny_cases=len(tiny),independent_tiny_charts=charts,
                fitted_transport_checks=checks,control_status=r['status'],gate_pass=gate,target_status=target_status,
                native_large_completeness_independently_proved=False,
                receipt_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
                audit_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                independent_helpers_sha256={str(Path(m.__file__).relative_to(ROOT)):hashlib.sha256(Path(m.__file__).read_bytes()).hexdigest() for m in (A,B,C)})
    (HERE/'audit.json').write_text(json.dumps(report,indent=2)+'\n'); print(json.dumps(report))

if __name__=='__main__': main()
