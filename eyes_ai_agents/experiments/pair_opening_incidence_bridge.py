"""Necessary common-opening geometry plus transported edge-intersection bits."""
import json,random,itertools
from collections import defaultdict,Counter
from pathlib import Path
from hashlib import sha256
import z3

def maps(p,breaks):
    e,t,w=p['E5'],p['E2'],p['W4']
    sets=[('E2',39,t[39:71],t[74:106])]
    copies=[t[39:62],t[74:97],p['W1'][34:57],p['W1'][64:87]]
    sets.extend(('E2',39,a,b) for a,b in itertools.combinations(copies,2))
    sets.extend([('E5',33,e[33:66],w[34:67]),('E5',66,e[66:99],w[68:101]),
                 ('E5',69,e[69:99],p['E4'][68:98]),('E5',69,w[71:101],p['E4'][68:98])])
    out=[]
    for panel,start,a,b in sets:
        batch=[]
        for i,pair in enumerate(zip(a,b)):
            if f'{panel}:{i+start}' in breaks:
                if batch:out.append(batch)
                batch=[]
            else:batch.append(pair)
        if batch:out.append(batch)
    return out


def projected(runs,visible,aux):
    parent={}
    def root(x):
        parent.setdefault(x,x)
        while parent[x]!=x:
            parent[x]=parent[parent[x]]
            x=parent[x]
        return x
    for run in runs:
        d=dict(run)
        assert len(d)==len(set(d.values())) and all(d[a]==b for a,b in run)
        ordinary=[a for a in d if a not in aux]
        assert all(d[a] not in aux for a in ordinary)
        for a,b in itertools.combinations(ordinary,2):
            x=root(tuple(sorted((a,b))))
            y=root(tuple(sorted((d[a],d[b]))))
            if x!=y:parent[x]=y
    clusters=defaultdict(list)
    for x in parent:
        if set(x)<=visible:clusters[root(x)].append(x)
    return [sorted(v) for v in clusters.values() if len(v)>1]


def solve(rows,omit,clusters,seconds):
    s=z3.SolverFor('QF_BV');s.set(timeout=seconds*1000)
    labels=sorted(set(x for row in rows for x in row[:7]))
    chart={i:z3.BitVec(f'c{i}',13) for i in labels}
    ones=lambda v:z3.And(v!=0,v&(v-1)==0)
    zero=z3.BitVecVal(0,13)
    for v in chart.values():s.add(ones(v&(v-1)))
    s.add(z3.Distinct(list(chart.values())))
    base=[z3.BitVec(f'g{i}',13) for i in range(6)]
    for v in base:s.add(ones(v&(v-1)))
    for j,row in enumerate(rows):
        a,b=[z3.BitVec(f'{k}{j}',13) for k in ('a','b')]
        s.add(ones(a),ones(b),a&1==0,z3.ULT(a,b),chart[row[0]]==a|b)
        for i,x in enumerate(base):
            if i==5 and j in omit:continue
            image=(x&~(a|b|1))|z3.If(x&1!=0,a,zero)|z3.If(x&a!=0,b,zero)|z3.If(x&b!=0,z3.BitVecVal(1,13),zero)
            s.add(chart[row[i+1]]==image)
    for pairs in clusters:
        val=[chart[a]&chart[b]!=0 for a,b in pairs]
        s.add(*[v==val[0] for v in val[1:]])
    status=s.check()
    out={'status':str(status)}
    if status==z3.sat:
        m=s.model();f={k:m.eval(v).as_long() for k,v in chart.items()}
        assert all(len({bool(f[a]&f[b]) for a,b in c})==1 for c in clusters)
        out['partial']=f
    return out


def main():
    src=Path('data/corpus.json');prior=Path('experiments/pair_static_second_break.json')
    p=json.loads(src.read_bytes())['full']; rows=list(p.values())
    known=set(x for row in rows for x in row[:7])
    items=json.loads(prior.read_bytes())['witnesses']
    out=[];controls={}
    for item in items:
        omit=tuple(list(p).index(k) for k in item['omit'])
        c=projected(maps(p,item['breaks']),known,set(item['q']))
        f=item['chart']
        fixed_bad=sum(len({bool(f[a]&f[b]) for a,b in pairs})>1 for pairs in c)
        if omit not in controls:
            rng=random.Random(2037+sum(1<<j for j in omit))
            edges={v:i for i,v in enumerate(f) if v<8192}
            planted=[]
            for run in maps(p,item['breaks']):
                perm=rng.sample(range(13),13);d=[]
                for x in rng.sample(list(edges),len(set(a for a,b in run))):
                    y=sum(1<<perm[j] for j in range(13) if x&(1<<j))
                    d.append((edges[x],edges[y]))
                planted.append(d)
            pc=projected(planted,known,set(item['q']))
            assert all(len({bool(f[a]&f[b]) for a,b in group})==1 for group in pc)
            controls[omit]=solve(rows,omit,pc,15)['status']
            assert controls[omit]=='sat'
        r=solve(rows,omit,c,15)
        out.append(dict(q=item['q'],omit=item['omit'],breaks=item['breaks'],constraints=sum(len(v)-1 for v in c),frozen_conflicts=fixed_bad,**r))
    print(Counter(r['status'] for r in out), min(r['frozen_conflicts'] for r in out),flush=True)
    rep=dict(results=out,controls={str(k):v for k,v in controls.items()},scope='Raw0. Exposed corpus. Shared opening chart, normal headers and all initial raw1..6 labels normal. Only header geometry and projected pair incidence equations on opening labels after splitting late maps at each break. No full late trajectories.',hashes={str(f):sha256(f.read_bytes()).hexdigest() for f in (src,prior,Path(__file__))})
    Path(__file__).with_suffix('.json').write_text(json.dumps(rep,indent=1))

if __name__=='__main__':main()
