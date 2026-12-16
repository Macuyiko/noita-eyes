"""Local finite header reconstruction. No remote source is executed/imported."""
from collections import Counter
from functools import lru_cache
import hashlib
import itertools
import json
import math
from pathlib import Path
import time

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,x):
    with p.open('x',encoding='utf-8') as f:json.dump(x,f,indent=2)
def compose(a,b):return tuple(a[b[i]] for i in range(len(a)))
def inverse(p):return tuple(p.index(i) for i in range(len(p)))
def order(p):
    pending=set(range(len(p)));lengths=[]
    while pending:
        a=min(pending);cycle=[]
        while a not in cycle:cycle.append(a);pending.remove(a);a=p[a]
        lengths.append(len(cycle))
    return math.lcm(*lengths)
def unrank(v):
    pool=list(range(6));p=[]
    for size in range(6,0,-1):q,v=divmod(v,math.factorial(size-1));p.append(pool.pop(q))
    return tuple(p)
def assignments(values):
    counts=Counter(values);keys=sorted(counts);prefix=[]
    def visit():
        if len(prefix)==len(values):yield tuple(prefix);return
        for v in keys:
            if counts[v]:counts[v]-=1;prefix.append(v);yield from visit();prefix.pop();counts[v]+=1
    yield from visit()

def main():
    started=time.monotonic();OUT.mkdir();perms=[unrank(v) for v in range(720)];lookup={p:i for i,p in enumerate(perms)}
    assert perms==sorted(set(perms)) and len(lookup)==720
    for i,p in enumerate(perms):assert lookup[p]==i and compose(p,inverse(p))==tuple(range(6))
    mul=[[lookup[compose(a,b)] for b in perms[:120]] for a in perms[:120]]
    @lru_cache(None)
    def subgroup(key):
        seen={0};todo=[0]
        while todo and len(seen)<120:
            a=todo.pop()
            for b in key:
                c=mul[a][b]
                if c not in seen:seen.add(c);todo.append(c)
        return tuple(sorted(seen))
    def generated(ids):return subgroup(tuple(sorted(set(ids))))
    def coset(q,G):return tuple(sorted(mul[h][q] for h in G))
    fixed=[tuple(i for i in range(6) if p[i]==i) for p in perms[:120]];orders=[order(p) for p in perms[:120]];inv=[lookup[inverse(p)] for p in perms[:120]];newline=[p.index(5) for p in perms[:120]]
    def p_event(ids):
        r,s,t=ids
        return orders[r]==4 and orders[s]==2 and inv[r]==t and mul[mul[s][r]][s]==t and set(fixed[r])&set(fixed[s])&set(fixed[t])=={0,5} and len(generated(ids))==8
    # Complete algebra controls precede the corpus header statistic.
    small=list(itertools.permutations(range(4)));sm={p:i for i,p in enumerate(small)};table=[[sm[compose(a,b)] for b in small] for a in small]
    for a,b,c in itertools.product(range(24),repeat=3):assert table[table[a][b]][c]==table[a][table[b][c]]
    R=(0,2,3,4,1,5);M=(0,1,4,3,2,5);C=(0,2,3,4,5,1);T=(0,2,3,1,5,4)
    geometric=generated([lookup[R],lookup[M]]);assert len(generated([lookup[R]]))==4 and len(geometric)==8 and len(generated([lookup[C],lookup[T]]))==120
    for middle in itertools.permutations(range(1,5)):
        change=(0,)+middle+(5,);back=inverse(change);r=lookup[compose(compose(change,R),back)];s=lookup[compose(compose(change,M),back)];assert p_event((r,s,inv[r]))
    save(OUT/'preflight.json',dict(status='PASS',rank_roundtrips=720,S4_associativity_triples=13824,direction_conjugations=24,known_group_orders=[4,8,120]))
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    full=json.loads(corpus.read_text())['full'];assert sum(map(len,full.values()))==1036;names=['E1','W1','E2','W2','E3','W3','E4','W4','E5'];ranks=[full[n][0] for n in names]
    bases=[v-v%5 for v in ranks];third=[v%5 for v in ranks];coords=[[v//25,v//5%5] for v in ranks];target=[5,5,5,3,4,3,4,3,4]
    def signature(ids):
        P=generated(ids[:3]);Q=generated(ids[3:]);return dict(ranks=ids,permutations=[perms[v] for v in ids],orders=[orders[v] for v in ids],fixed=[fixed[v] for v in ids],newline_preimages=[newline[v] for v in ids],
            P_group=list(P),P_order=len(P),Q_order=len(Q),east_cosets=len({coset(ids[i],P) for i in [4,6,8]}),west_cosets=len({coset(ids[i],P) for i in [3,5,7]}),P_named_D4=p_event(tuple(ids[:3])))
    observed=signature(ranks);P=set(observed['P_group']);geom=set(geometric)
    counts=dict(all=0,in_range=0,distinct=0,typed=0,p_d4=0,q_s5=0,p_d4_and_q_s5=0,full=0);survivors=[];stream=hashlib.sha256();admissible=hashlib.sha256()
    for assignment in assignments(third):
        assert time.monotonic()-started<120
        counts['all']+=1;stream.update(bytes(assignment));ids=[base+v for base,v in zip(bases,assignment)]
        if max(ids)>82:continue
        counts['in_range']+=1
        if len(set(ids))!=9:continue
        counts['distinct']+=1;admissible.update(bytes(ids))
        typed=[newline[v] for v in ids]==target;pd4=p_event(tuple(ids[:3]));qs5=all(fixed[v]==(0,) for v in ids[3:]) and len(generated(ids[3:]))==120
        counts['typed']+=int(typed);counts['p_d4']+=int(pd4);counts['q_s5']+=int(qs5);counts['p_d4_and_q_s5']+=int(pd4 and qs5)
        if typed and pd4 and qs5:
            sig=signature(ids)
            if sig['east_cosets']==3 and sig['west_cosets']==1:counts['full']+=1;survivors.append(dict(third=list(assignment),signature=sig))
    classes=set()
    for s in survivors:
        a=s['third'];b=list(a);b[3],b[7]=b[7],b[3];classes.add(min(tuple(a),tuple(b)))
    report=dict(experiment='N97',phase='B',panel_order=names,selected_intervals={n:[0,1] for n in names},corpus_sha256=sha(corpus),full_cells=1036,selected_header_cells=9,unused_body_cells=1027,
        observed=observed,graph_coordinates=coords,third_multiset=sorted(third),target_newline_word=target,counts=counts,survivors=survivors,classes_under_W2_W4_swap=len(classes),
        geometric_check=dict(P_group=sorted(P),literal_geometric_D4=sorted(geom),equal=P==geom,intersection=sorted(P&geom)),
        assignment_stream_sha256=stream.hexdigest(),admissible_stream_sha256=admissible.hexdigest(),elapsed=time.monotonic()-started,
        source_selected_statistic=True,out_of_sample_prediction=False,body_decoder=False,creator_authentication=False,solution_claim=False,
        hashes={f:sha(HERE/f) for f in ['PROTOCOL_A.md','PROTOCOL_B.md','rebuild.py','source/report_tool.json','source/definition_tool.json']},preflight_sha256=sha(OUT/'preflight.json'))
    save(OUT/'report.json',report);print('N97counts',counts,'classes',len(classes),'seconds',report['elapsed'],flush=True);print('headers',ranks,'P',observed['P_group'],'geometryequal',P==geom,'intersection',len(P&geom))
if __name__=='__main__':main()
