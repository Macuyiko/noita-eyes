import hashlib
import itertools
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
W=[(2,40,2,75,31),(6,58,8,59,32),(6,69,7,72,33),(0,34,1,34,16)]
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def sign(p):
    seen=set();k=0
    for a in range(len(p)):
        if a in seen:continue
        k+=1;x=a
        while x not in seen:seen.add(x);x=p[x]
    return (len(p)-k)%2


def transformed(p,s,n):
    if s>=n*n:return s
    a,b=divmod(s,n);out=[p[a],p[b]]
    if sign(p):out.reverse()
    return n*out[0]+out[1]


def valid(rows,q,windows,n,actions=None):
    assert sorted(q)==list(range(len(q)))
    for j,(a,s,b,t,l) in enumerate(windows):
        value=sum(q[c]<n*n and q[c]//n!=q[c]%n for c in rows[a][:s]+rows[b][:t])%2
        ps=[actions[j]] if actions is not None else itertools.permutations(range(n))
        if not any(sign(p)==value and all(transformed(p,q[c],n)==q[d] for c,d in zip(rows[a][s:s+l],rows[b][t:t+l])) for p in ps):return False
    return True


def structure(rows,windows,n,aux):
    groups=[{x} for x in range(n*n+aux)]
    for a,s,b,t,l in windows:
        for c,d in zip(rows[a][s:s+l],rows[b][t:t+l]):
            x=next(g for g in groups if c in g);y=next(g for g in groups if d in g)
            if x is not y:x|=y;groups.remove(y)
    forced={x for g in groups if len(g)>n+aux for x in g}
    return forced


def check(receipt,rows,windows,n,aux):
    assert receipt['input_sha256']==digest(rows) and receipt['windows_sha256']==digest(windows)
    forced=structure(rows,windows,n,aux);assert sorted(forced)==receipt['forced']
    a,s,b,t,l=windows[-1];last=dict(zip(rows[a][s:s+l],rows[b][t:t+l]));fixed={x for x,y in last.items() if x==y}
    paired=list(zip(rows[a][s:s+l],rows[b][t:t+l]))
    coherent=len({x:y for x,y in paired})==len({y:x for x,y in paired})==len(set(paired))
    noninv=any(x in last and last[x] in last and len({x,last[x],last[last[x]]})==3 for x in last)
    expected=[]
    for length in range(1,n+1):
        for part in itertools.combinations_with_replacement(range(1,n+1),length):
            if sum(part)!=n:continue
            p=[]
            for size in part:
                offset=len(p);p.extend(offset+(k+1)%size for k in range(size))
            offdiag=sum(transformed(p,n*x+y,n)==n*x+y for x in range(n) for y in range(n) if x!=y)
            allfixed=sum(transformed(p,slot,n)==slot for slot in range(n*n+aux))
            if offdiag<len(fixed&forced) or allfixed<len(fixed):continue
            if noninv and all(p[p[x]]==x for x in range(n)):continue
            expected.append(p)
    if coherent:assert sorted(expected)==sorted(receipt['stutters'])
    else:assert receipt['status']=='INFEASIBLE' # Invalid raw map is rejected before its stutter bounds matter.
    log=(HERE/(receipt['name']+'.log')).read_text();assert sha(HERE/(receipt['name']+'.log'))==receipt['log_sha256']
    assert receipt['search_start_lines']==[line for line in log.splitlines() if 'Starting search at' in line]
    if 'chart' in receipt:
        q=receipt['chart'];ps=receipt['actions'];assert valid(rows,q,windows,n,ps)
        assert sorted(q)==list(range(n*n+aux)) and all(q[x]<n*n and q[x]//n!=q[x]%n for x in forced)
        assert list(map(sign,ps))==receipt['parities'] and ps[-1] in receipt['stutters']
        assert all(q.index(x)<q.index(x+1) for x in range(n*n,n*n+aux-1))
        if receipt['fixed_key_sha256'] is not None:assert digest(q)==receipt['fixed_key_sha256']
    return dict(name=receipt['name'],status=receipt['status'],search_start_lines=receipt['search_start_lines'])


def main():
    r=json.loads((HERE/'result.json').read_bytes());p=json.loads((HERE/'preflight.json').read_bytes());assert r['complete'] and p['hashes']==r['hashes']
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h
    tiny=[]
    for f in p['tiny']:
        count=sum(valid(f['rows'],q,f['windows'],2) for q in itertools.permutations(range(5)))
        assert count==f['valid_charts'] and ('chart' in f['fit'])==bool(count)
        check(f['fit'],f['rows'],f['windows'],2,1);tiny.append(count)
    sources=json.loads((ROOT/'experiments/twisted_branch_parity/result.json').read_bytes())['sources']
    oldaudit=json.loads((ROOT/'experiments/twisted_branch_parity/audit.json').read_bytes());assert oldaudit['status']=='PASS' and oldaudit['result_sha256']==sha(ROOT/'experiments/twisted_branch_parity/result.json')
    known=[];phases=[]
    for i,s in enumerate(sources):
        q=p['supplied'][i]['chart'];raw=[s['labels'].index(c) for c in range(83)];g=[6,7,8,0,1,2,3,4,5]
        expected=[transformed(g,x,9) for x in raw]
        if expected.index(81)>expected.index(82):expected=[82 if x==81 else 81 if x==82 else x for x in expected]
        assert q==expected and all((q[c]<81 and q[c]//9!=q[c]%9)==(c in s['true_normal']) for c in range(83))
        assert sum(map(len,s['rows']))==1036
        known.append(check(p['supplied'][i],s['rows'],W,9,2))
        if i<len(r['phases']):
            f=r['phases'][i];assert f['budget']==180 and f['workers']==16 and f['fixed_key_sha256'] is None
            phases.append(check(f,s['rows'],W,9,2))
    actual=None
    if r['actual'] is not None:
        full=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];rows=[full[x] for x in NAMES];assert sum(map(len,rows))==1036
        f=r['actual'];assert f['budget']==180 and f['workers']==16 and f['fixed_key_sha256'] is None
        actual=check(f,rows,W,9,2)
        if 'parities' in f:assert f['parities'][0]==1 and f['parities'][3]==0
    else:assert r['stop']=='unknown geometry/type recovery gate failed'
    out=dict(status='PASS',tiny_complete_chart_counts=tiny,supplied=known,phases=phases,actual=actual,
             result_sha256=sha(HERE/'result.json'),auditor_sha256=sha(Path(__file__)),
             scope='Independent cycle-parity/full-slot/static-aux/prefix/raw-data/tiny-oracle/control-conjugacy/witness/log checks; no full history or UNSAT certificate')
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8');print(json.dumps(out,indent=2))


if __name__=='__main__':main()
