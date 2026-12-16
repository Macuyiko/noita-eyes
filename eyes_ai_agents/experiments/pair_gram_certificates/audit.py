"""Exact certificate replay; numerical eigenvectors never needed for validity."""
import hashlib
import itertools
import json
import math
from pathlib import Path
import random
import time

HERE=Path(__file__).resolve().parent;ROOT=HERE.parent.parent;OLD=ROOT/'experiments/pair_readout'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def matrix(included,edges,total=83):
    g=[[0]*total for _ in range(total)]
    for x in included:g[x][x]=2
    for x,y in edges:g[x][y]=g[y][x]=1
    return g
def quadratic(g,v):return sum(v[i]*g[i][j]*v[j] for i in range(len(v)) for j in range(len(v)))

def degree_check(c):
    included=set(c['included']);edges={tuple(sorted(e)) for e in c['relation_edges']}
    assert len(included)==78 and len(edges)==len(c['relation_edges'])
    assert all(a in included and b in included and a!=b for a,b in edges)
    assert all(sum(x in e for e in edges)==(22 if x in included else 0) for x in range(83))
    for m in c['maps']:
        assert len({x for x,y in m})==len(m) and len({y for x,y in m})==len(m)
        assert all((x in included)==(y in included) for x,y in m)
        for (a,b),(c0,d) in itertools.combinations(m,2):
            assert (tuple(sorted((a,c0))) in edges)==(tuple(sorted((b,d))) in edges)

def cert_check(g,c):
    assert c['status']=='CERTIFICATE'
    v=c['initial'][:];assert len(v)==83 and max(map(abs,v))==c['proposal_scale']
    assert c['proposal_scale'] in [16,32,64,128,256,512,1024]
    value=quadratic(g,v);assert value==c['initial_value']<0
    for record in c['deletion_trace']:
        possibilities=[]
        for i,x in enumerate(v):
            if x:
                trial=v[:];trial[i]=0;after=quadratic(g,trial)
                if after<0:possibilities.append((after,i))
        after,i=min(possibilities)
        assert record==dict(index=i,coefficient=v[i],before=value,after=after)
        v[i]=0;value=after
    for i,x in enumerate(v):
        if x:
            trial=v[:];trial[i]=0;assert quadratic(g,trial)>=0
    common=math.gcd(*v);assert common==c['normalization_gcd']
    v=[x//common for x in v]
    if next(x for x in v if x)<0:v=[-x for x in v]
    assert v==c['vector'] and sum(x!=0 for x in v)==c['support']
    assert quadratic(g,v)==c['value']<0
    support=[i for i,x in enumerate(v) if x]
    assert c['active_terms']==[[i,2*v[i]*v[i]] for i in support]
    assert c['adjacency_terms']==[[i,j,2*v[i]*v[j]] for i,j in itertools.combinations(support,2)]
    included={i for i in range(83) if g[i][i]==2}
    lhs=sum(coef for i,coef in c['active_terms'] if i in included)+sum(coef*g[i][j] for i,j,coef in c['adjacency_terms'])
    assert lhs==c['value']

def true_matrix(edges):
    pairs=[tuple(p) for p in edges if p is not None]
    assert sorted(pairs)==list(itertools.combinations(range(13),2)) and len(edges)==83
    b=[[int(p is not None and card in p) for card in range(13)] for p in edges]
    g=[[sum(x*y for x,y in zip(a,c)) for c in b] for a in b]
    # B^T B=11I+J proves full column rank13 and the stated complete-pair spectrum.
    assert all(sum(row[i]*row[j] for row in b)==(12 if i==j else 1) for i in range(13) for j in range(13))
    active=[int(p is not None) for p in edges]
    assert all(sum(g[i][k]*g[k][j] for k in range(83))==11*g[i][j]+4*active[i]*active[j] for i in range(83) for j in range(83))
    return b,g

def main():
    start=time.perf_counter();r=json.loads((HERE/'result.json').read_bytes())
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h,name
    degree=json.loads((OLD/'degree.json').read_bytes());geometry=json.loads((OLD/'geometry.json').read_bytes())
    originals=[]
    for j,p in enumerate(degree['plants']):originals.append((f'N614_source{j}',p['maps'],p['fit']))
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    for old in degree['results']:
        rebuilt=[]
        for left,right in old['coordinates']:
            pairs=[(rows[a][i],rows[b][j]) for (a,i),(b,j) in zip(left,right)];m=dict(pairs)
            assert len(left)==len(right) and all(m[x]==y for x,y in pairs);rebuilt.append(sorted(m.items()))
        assert rebuilt==[sorted(map(tuple,m)) for m in old['maps']]
        originals.append(('N614_actual_'+('full' if old['full'] else 'main'),old['maps'],old['fit']))
    old=geometry['plants'][0];candidate=next(x for x in old['fit']['trace'] if 'relation_edges' in x)
    originals.append(('N615_source_candidate0',old['maps'],candidate))
    assert len(originals)==len(r['candidates'])==6
    matrices=[]
    for c,(name,maps,fit) in zip(r['candidates'],originals):
        assert (c['name'],c['maps'],c['included'],c['relation_edges'])==(name,maps,fit['included'],fit['relation_edges'])
        degree_check(c);g=matrix(c['included'],c['relation_edges']);cert_check(g,c['certificate']);matrices.append(g)
    assert len(r['positives'])==19
    for j,p in enumerate(r['positives']):
        if j<16:
            rng=random.Random(685000+j);labels=rng.sample(range(83),83);edges=[None]*83
            for label,pair in zip(labels,itertools.combinations(range(13),2)):edges[label]=list(pair)
            assert p['seed']==685000+j and p['name']==f'fresh{j}' and p['edges']==edges
        else:assert p['edges']==degree['plants'][j-16]['truth']['edges']
        assert digest(p['edges'])==p['chart_sha256'];b,g=true_matrix(p['edges'])
        assert p['rank_diagnostic']==13 and p['spectrum_max_error']<1e-7
        assert p['proposal']['status']=='NO_NEGATIVE_PROPOSAL'
        values=[]
        for c in r['candidates']:
            v=c['certificate']['vector'];sums=[sum(v[i]*b[i][j] for i in range(83)) for j in range(13)]
            value=sum(x*x for x in sums);assert value==quadratic(g,v)>=0;values.append(value)
        assert values==p['cut_values']
    assert r['cross_values']==[[quadratic(g,c['certificate']['vector']) for g in matrices] for c in r['candidates']]
    tiny=r['tiny_negative'];assert quadratic(matrix(tiny['included'],tiny['edges'],6),tiny['vector'])==tiny['value']==-2
    assert r['actual_fits']==0 and r['recovery_claim'] is False
    output=dict(status='PASS',seconds=time.perf_counter()-start,integer_certificates=6,positive_charts=19,
                support_sizes=[c['certificate']['support'] for c in r['candidates']],actual_fits=0,
                result_sha256=sha(HERE/'result.json'),audit_code_sha256=sha(HERE/'audit.py'))
    (HERE/'audit.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8');print(json.dumps(output),flush=True)

if __name__=='__main__':main()
