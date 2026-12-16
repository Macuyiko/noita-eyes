"""Certify all match optima by integer primal/dual equality, no optimizer import."""
import collections,hashlib,itertools,json,random
from fractions import Fraction
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
r=json.loads((P/'result.json').read_bytes())
assert r['corpus_sha256']==sha((ROOT/'data/corpus.json').read_bytes())
assert r['code_sha256']==sha((P/'run.py').read_bytes()) and r['plan_sha256']==sha((P/'PLAN.md').read_bytes())
rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
windows=[['E2',39,'E2',74,32],['E4',57,'E5',58,33],['E4',68,'W4',71,34]];assert windows==r['windows']

def project(v,d):return (v%25,5*(v//25)+v%5,v//5)[d]
def certificate(M,c):
    n=len(M);q=c['assignment'];u=c['u'];v=c['v']
    assert sorted(q)==list(range(n)) and len(u)==len(v)==n
    assert all(u[i]+v[j]<=-M[i][j] for i in range(n) for j in range(n))
    cost=sum(-M[i][q[i]] for i in range(n))
    assert cost==sum(u)+sum(v)==-c['coverage']
    # Transpose / inverse is independently certified optimal too.
    inverse=[q.index(j) for j in range(n)]
    assert sum(M[inverse[j]][j] for j in range(n))==c['coverage']
    return c['coverage']

def matrix(a,b,d):
    M=[[0]*25 for _ in range(25)]
    for x,y in zip(a,b):M[project(x,d)][project(y,d)]+=1
    return M

assert len(r['fixtures']['tiny'])==100
for item in r['fixtures']['tiny']:
    M=item['matrix'];c=item['certificate'];n=len(M);value=certificate(M,c)
    assert value==max(sum(M[i][q[i]] for i in range(n)) for q in itertools.permutations(range(n)))
for d,p in enumerate(r['fixtures']['plants']):
    assert p['drop']==d and len(p['a'])==len(p['b'])==99
    assert sorted(p['raw_key'])==list(range(83)) and p['raw_key_sha256']==sha(dump(p['raw_key'])) and p['input_sha256']==sha(dump([p['a'],p['b']]))
    assert p['b']==[p['raw_key'][v] for v in p['a']]
    g={int(k):v for k,v in p['expected_projected_key'].items()}
    assert all(project(p['raw_key'][x],d)==g[project(x,d)] for x in range(83))
    for field,b in [('positive',p['b']),('negative',p['damaged'])]:
        c=p[field];M=matrix(p['a'],b,d);assert c['matrix']==M and c['length']==99
        value=certificate(M,c)
        if field=='positive':
            assert value==99 and all(c['assignment'][a]==b for a,b in g.items())
            inverse=[c['assignment'].index(j) for j in range(25)];assert all(inverse[b]==a for a,b in g.items())
        else:assert value<99

assert len(r['cases'])==513
rng=random.Random(304001);summaries=[];checks=0
for i,case in enumerate(r['cases']):
    q=list(range(83))
    if i:rng.shuffle(q)
    assert case['index']==i and case['permutation']==q and case['key_sha256']==sha(dump(q))
    data={name:[q[v] for v in row] for name,row in rows.items()}
    assert case['input_sha256']==sha(dump(data)) and list(map(len,data.values()))==list(map(len,rows.values()))
    # Entire raw repetition pattern and all counts are preserved up to same q.
    assert collections.Counter(v for row in data.values() for v in row)==collections.Counter({q[k]:v for k,v in collections.Counter(x for row in rows.values() for x in row).items()})
    minima=[]
    assert len(case['certificates'])==3
    for d,certs in enumerate(case['certificates']):
        assert len(certs)==3;scores=[]
        for (na,a,nb,b,n),c in zip(windows,certs):
            aa=data[na][a:a+n];bb=data[nb][b:b+n];M=matrix(aa,bb,d)
            assert c['length']==n and c['matrix']==M
            f={};g={}
            for x,y in zip(aa,bb):assert f.setdefault(x,y)==y and g.setdefault(y,x)==x
            value=certificate(M,c);scores.append(Fraction(value,n));checks+=1
        minima.append(min(scores))
    expected=dict(minima=[[f.numerator,f.denominator] for f in minima],best=[max(minima).numerator,max(minima).denominator]);assert expected==case['summary'];summaries.append(minima)
actual=summaries[0];comparisons={}
for label,value,vals in [('drop_first',actual[0],[s[0] for s in summaries[1:]]),('best_drop',max(actual),[max(s) for s in summaries[1:]])]:
    comparisons[label]=dict(lower=sum(x<value for x in vals),equal=sum(x==value for x in vals),higher=sum(x>value for x in vals))
assert comparisons==r['control_comparison'] and checks==4617
out=dict(result_sha256=sha((P/'result.json').read_bytes()),checker_sha256=sha(Path(__file__).read_bytes()),production_optimality_certificates=checks,tiny_assignment_oracles=100,positive_fixture_certificates=3,damaged_fixture_certificates=3,global_label_controls=512,control_comparison=comparisons,scope='Explicitnewapproximatemetric/notreplicationofundefined75percent/noPTorstateinference')
(P/'check.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
