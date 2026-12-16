from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
W=[('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)]
STUTTERS=[[0,1,2,3,4,5,7,8,6],[0,1,2,3,5,6,7,8,4]]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def sign(p):
    seen=set();cycles=0
    for a in range(len(p)):
        if a in seen:continue
        cycles+=1;x=a
        while x not in seen:seen.add(x);x=p[x]
    return (len(p)-cycles)%2


def action(p,pair):
    q=[p[x] for x in pair]
    return tuple(q[::-1] if sign(p) else q)


def formula(name):
    meta=json.loads((HERE/(name+'.meta.json')).read_bytes());n=meta['n'];labels=meta['labels'];k=len(meta['signs']);pairs=list(itertools.combinations(range(n),2));r=len(pairs)
    maps=[{int(c):d for c,d in m.items()} for m in meta['maps']]
    left={c:[2*n*i+a+1 for a in range(n)] for i,c in enumerate(labels)}
    right={c:[2*n*i+n+a+1 for a in range(n)] for i,c in enumerate(labels)}
    offset=2*n*len(labels)
    g=[[[offset+j*n*n+a*n+b+1 for b in range(n)] for a in range(n)] for j in range(k)]
    invstart=offset+k*n*n
    inv=[[invstart+j*r+i+1 for i in range(r)] for j in range(k)]
    xorstart=invstart+k*r;expected=Counter();xor_defs=[]
    def add(c):expected[tuple(sorted(c))]+=1
    def one(row):
        add(row)
        for a,b in itertools.combinations(row,2):add([-a,-b])
    for row in list(left.values())+list(right.values()):one(row)
    for c in labels:
        for a in range(n):add([-left[c][a],-right[c][a]])
    for c,d in itertools.combinations(labels,2):
        for a,b in itertools.permutations(range(n),2):add([-left[c][a],-right[c][b],-left[d][a],-right[d][b]])
    for p in g:
        for row in p:one(row)
        for col in zip(*p):one(list(col))
    for j in range(k):
        for flag,(a,b) in zip(inv[j],pairs):
            for x in range(n):
                for y in range(n):add([-g[j][a][x],-g[j][b][y],flag if x>y else -flag])
        prefix=inv[j][0]
        for i,flag in enumerate(inv[j][1:]):
            z=xorstart+j*(r-1)+i+1;xor_defs.append([z,prefix,flag])
            # Generate XOR CNF from its forbidden truth assignments.
            for a,b,c in itertools.product((0,1),repeat=3):
                if (a^b)!=c:add([(-v if value else v) for v,value in zip((prefix,flag,z),(a,b,c))])
            prefix=z
        add([prefix if meta['signs'][j] else -prefix])
    for j,m in enumerate(maps):
        flip=meta['signs'][j] if j<k else sign(meta['last'])
        for c,d in m.items():
            for src,dst in ((left,right if flip else left),(right,left if flip else right)):
                for a in range(n):
                    if j<k:
                        for b in range(n):add([-src[c][a],-g[j][a][b],dst[d][b]])
                    else:add([-src[c][a],dst[d][meta['last'][a]]])
    fixed=sorted(c for c,d in maps[-1].items() if c==d)
    if fixed:
        c=fixed[0]
        for a in range(n):
            for b in range(a+1):add([-left[c][a],-right[c][b]])
    lines=(HERE/(name+'.cnf')).read_text().splitlines();header=lines[0].split();clauses=[list(map(int,line.split()))[:-1] for line in lines[1:]]
    assert int(header[2])==meta['top']==xorstart+k*(r-1)
    assert int(header[3])==len(clauses)==sum(expected.values())
    assert Counter(tuple(sorted(c)) for c in clauses)==expected
    assert {int(c):v for c,v in meta['left'].items()}==left and {int(c):v for c,v in meta['right'].items()}==right
    assert meta['matrices']==g and meta['inversions']==inv and meta['xors']==xor_defs
    return meta,maps,left,right,g,inv,xor_defs,clauses


def replay(chart,ps,maps,signs,last):
    assert len(set(map(tuple,chart.values())))==len(chart)
    assert ps[-1]==last and list(map(sign,ps[:-1]))==signs
    for m,p in zip(maps,ps):
        assert sorted(p)==list(range(len(p)))
        for c,d in m.items():assert action(p,chart[c])==tuple(chart[d])


def main():
    r=json.loads((HERE/'result.json').read_bytes());assert r['complete']
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h
    sources=json.loads((HERE/'sources.json').read_bytes());assert sha(HERE/'sources.json')==r['sources_sha256']
    allreceipts=[x['receipt'] for x in r['tiny']]+r['controls']+r['actual'];clauseschecked=0
    for receipt in allreceipts:
        name=receipt['name'];meta,maps,left,right,g,inv,xors,clauses=formula(name);clauseschecked+=len(clauses)
        assert sha(HERE/(name+'.cnf'))==receipt['cnf_sha256'] and sha(HERE/(name+'.meta.json'))==receipt['meta_sha256']
        if receipt['status']=='SAT':
            mp=HERE/(name+'.model.json');assert sha(mp)==receipt['model_sha256'];model=json.loads(mp.read_bytes());truth={v for v in model['values'] if v>0}
            assert all(any(l in truth if l>0 else -l not in truth for l in c) for c in clauses)
            chart={int(c):p for c,p in model['chart'].items()};replay(chart,model['actions'],maps,meta['signs'],meta['last'])
        if name.startswith('source'):
            s=sources[int(name[-1])];chart={int(c):p for c,p in s['chart'].items()};fixed=sorted(c for c,d in maps[-1].items() if c==d)
            if fixed and chart[fixed[0]][0]>chart[fixed[0]][1]:chart={c:p[::-1] for c,p in chart.items()}
            vals=[False]*(meta['top']+1)
            for c,(a,b) in chart.items():vals[left[c][a]]=True;vals[right[c][b]]=True
            for j,p in enumerate(s['actions'][:-1]):
                for a,b in enumerate(p):vals[g[j][a][b]]=True
                for v,(a,b) in zip(inv[j],itertools.combinations(range(9),2)):vals[v]=p[a]>p[b]
            for z,a,b in xors:vals[z]=vals[a]!=vals[b]
            assert all(any(vals[abs(l)]==(l>0) for l in c) for c in clauses)
    tinycounts=[];pairs=list(itertools.permutations(range(3),2));perms=list(itertools.permutations(range(3)))
    for t in r['tiny']:
        maps=[{int(c):d for c,d in m.items()} for m in t['maps']]
        count=sum(all(action(t['last'],q[c])==q[d] for c,d in maps[-1].items()) and any(all(action(p,q[c])==q[d] for c,d in maps[0].items()) for p in perms if sign(p)) for q in itertools.permutations(pairs))
        assert count==t['valid_charts'];tinycounts.append(count)
    expectedcases={(tuple([1,a,b]),tuple(p)) for a,b,p in itertools.product((0,1),(0,1),STUTTERS)}
    assert {(tuple(c['signs']),tuple(c['last'])) for c in r['cases']}==expectedcases
    raw=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,raw.values()))==1036
    labels=set(r['actual_labels']);assert len(labels)==68 and set(raw['E2'][40:75])<=labels
    maps=[{c:d for c,d in dict(zip(raw[a][s:e],raw[b][t:t+e-s])).items() if c in labels} for a,s,e,b,t in W]
    assert maps==[{int(c):d for c,d in m.items()} for m in r['actual_maps']]
    fullmaps=[dict(zip(raw[a][s:e],raw[b][t:t+e-s])) for a,s,e,b,t in W]
    groups=[{c} for c in range(83)]
    for m in fullmaps:
        for c,d in m.items():
            x=next(g for g in groups if c in g);y=next(g for g in groups if d in g)
            if x is not y:x|=y;groups.remove(y)
    assert max(groups,key=len)==labels
    fixed=sum(c==d for c,d in maps[-1].items());assert fixed==8
    assert maps[-1][51]==26 and maps[-1][26]==20
    allowed=[]
    for length in range(1,10):
        for part in itertools.combinations_with_replacement(range(1,10),length):
            if sum(part)!=9:continue
            p=[]
            for size in part:
                start=len(p);p.extend(start+(i+1)%size for i in range(size))
            if all(p[p[i]]==i for i in range(9)):continue
            if sum(action(p,q)==q for q in itertools.permutations(range(9),2))>=8:allowed.append(p)
    assert sorted(allowed)==sorted(STUTTERS)
    for c,source in zip(r['cases'],sources):
        control=next(x for x in r['controls'] if x['name']==f'source{c["index"]}')
        assert control['signs']==c['signs'] and control['last']==c['last'] and control['limit']==180 and control['conflict_cap']==900000
        meta=json.loads((HERE/(control['name']+'.meta.json')).read_bytes())
        assert meta['maps']==[{str(k):v for k,v in m.items()} for m in source['maps']]
        actual=next(x for x in r['actual'] if x['name']==f'actual{c["index"]}')
        assert actual['signs']==c['signs'] and actual['last']==c['last'] and actual['limit']==180 and actual['conflict_cap']==900000
        meta=json.loads((HERE/(actual['name']+'.meta.json')).read_bytes())
        assert [{int(k):v for k,v in m.items()} for m in meta['maps']]==maps and set(meta['labels'])==labels
    checks=[t['check'] for t in r['tiny'] if t['check']]+r['checks'];checked=[]
    for ch in checks:
        if not ch['verified']:continue
        name=ch['name'];receipt=next(x for x in allreceipts if x['name']==name)
        assert sha(HERE/(name+'.cnf'))==ch['cnf_sha256']==receipt['cnf_sha256']
        assert sha(HERE/(name+'.drup'))==ch['proof_sha256']==receipt['proof_sha256']
        assert sha(HERE/(name+'.check.log'))==ch['log_sha256']
        assert sha(ROOT/'experiments/ordered_unsat_proof/drat-trim.exe')==ch['checker_sha256']
        assert any(line.strip()=='s VERIFIED' for line in (HERE/(name+'.check.log')).read_text().splitlines())
        checked.append(name)
    assert r['certified']==(len(r['actual'])==8 and all(x['status']=='UNSAT' for x in r['actual']) and all(f'actual{i}' in checked for i in range(8)))
    out=dict(status='PASS',semantically_regenerated_clauses=clauseschecked,tiny_oracle_counts=tinycounts,verified_certificates=checked,
             complete_eight_case_cover=True,certified=r['certified'],result_sha256=sha(HERE/'result.json'),auditor_sha256=sha(Path(__file__)),
             scope='Independent formula-indexed clause multiset/known-truth/SAT/tiny-oracle/raw-case and independent proof-artifact/log audit; no actual plaintext')
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8');print(json.dumps(out,indent=2))


if __name__=='__main__':main()
