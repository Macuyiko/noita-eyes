"""Independent codec/canonicalization/valuation; builder reused only for CNF."""
import gzip
import itertools
import json
from hashlib import sha256
from pathlib import Path
import master

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]

def sha(p):return sha256(p.read_bytes()).hexdigest()
def digest(v):return sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def sat(c,v):return any(v[abs(z)]==(z>0) for z in c)

def canonical(q,n):
    pairs=list(itertools.combinations(range(n),2));index={p:i for i,p in enumerate(pairs)}
    columns=[sum(1<<(len(q)-1-c) for c,s in enumerate(q) if s<len(pairs) and x in pairs[s]) for x in range(n)]
    order=sorted(range(n),key=lambda x:columns[x],reverse=True);p=[order.index(x) for x in range(n)]
    return [index[tuple(sorted(p[x] for x in pairs[s]))] if s<len(pairs) else s for s in q],p

def codec(rows,q,deck,windows,n):
    pairs=list(itertools.combinations(range(n),2));words=[];hist=[]
    for row in rows:
        pos=[deck.index(x) for x in range(n)];history=[pos[:]];word=[]
        for c in row:
            if q[c]>=len(pairs):word.append(['aux',c]);history.append(pos[:]);continue
            a,b=pairs[q[c]]
            if pos[a]>pos[b]:a,b=b,a
            lo,hi=pos[a],pos[b]
            if lo==0:return None
            pivot=pos.index(0);before=pos[:]
            pos[a]=0;pos[b]=lo;pos[pivot]=hi
            reverse=[lo if x==0 else hi if x==lo else 0 if x==hi else x for x in pos]
            assert reverse==before
            word.append([lo,hi]);history.append(pos[:])
        words.append(word);hist.append(history)
    if any(words[a][s:s+l]!=words[b][t:t+l] for a,s,b,t,l in windows):return None
    return words,hist

def valuation(m,rows,windows,q,deck):
    n=m['n'];total=len(q);pairs=list(itertools.combinations(range(n),2));v=[False]*(m['top']+1)
    result=codec(rows,q,deck,windows,n);assert result is not None
    words,hist=result
    qvar=lambda c,s:1+c*total+s
    bit=lambda c,x:1+total*total+c*n+x
    normal=lambda c:1+total*total+total*n+c
    gstart=total*total+total*n+total
    for c,s in enumerate(q):
        v[qvar(c,s)]=True;v[normal(c)]=s<len(pairs)
        if s<len(pairs):
            for x in pairs[s]:v[bit(c,x)]=True
    for j,(a,s,b,t,l) in enumerate(windows):
        p=[hist[b][t].index(hist[a][s][x]) for x in range(n)]
        for x,y in enumerate(p):v[1+gstart+j*n*n+x*n+y]=True
    cursor=gstart+len(windows)*n*n
    groups=[[qvar(c,s) for s in range(total)] for c in range(total)]
    groups += [[qvar(c,s) for c in range(total)] for s in range(total)]
    for j in range(len(windows)):
        groups += [[1+gstart+j*n*n+x*n+y for y in range(n)] for x in range(n)]
        groups += [[1+gstart+j*n*n+x*n+y for x in range(n)] for y in range(n)]
    for group in groups:
        for i in range(len(group)-1):cursor+=1;v[cursor]=any(v[z] for z in group[:i+1])
    extra=m['extra'];assert cursor==extra['old_top'];v[extra['true']]=True
    assert extra['true']==cursor+1;cursor+=1
    for x,z in enumerate(extra['pivot']):cursor+=1;assert z==cursor;v[z]=x==deck[0]
    last={}
    for p,t,c,zs in extra['events']:
        assert c==rows[p][t];last.setdefault(p,{deck[0]})
        if q[c]<len(pairs):last[p]=set(pairs[q[c]])
        for x,z in enumerate(zs):cursor+=1;assert z==cursor;v[z]=x in last[p]
    for a,s,b,t,left,right in extra['heads']:
        for x,z in enumerate(left):cursor+=1;assert z==cursor;v[z]=hist[a][s][x]==0
        for x,z in enumerate(right):cursor+=1;assert z==cursor;v[z]=hist[b][t][x]==0
    for e,a,b,z in extra['prefixes']:
        cursor+=1;assert z==cursor
        v[z]=(v[abs(e)]==(e>0)) and v[a]==v[b]
    assert cursor==m['top'];return v

def cnf(path):
    data=gzip.open(path,'rb').read();lines=data.decode().splitlines();header=lines[0].split()
    clauses=[list(map(int,s.split()))[:-1] for s in lines[1:]]
    assert len(clauses)==int(header[3]);return sha256(data).hexdigest(),int(header[2]),clauses

def phase(receipt,rows,windows,truths):
    name=receipt['name'];n=receipt['n'];m=master.build(rows,windows,n,receipt['aux'])
    h,top,clauses=cnf(HERE/(name+'.cnf.gz'))
    assert h==receipt['cnf_sha256'] and top==m['top'] and clauses==m['clauses']
    retained=[]
    for q,deck in truths:
        v=valuation(m,rows,windows,q,deck);assert all(sat(c,v) for c in clauses);retained.append(v)
    seen=set();full=0
    for r in receipt['records']:
        q=r['chart'];assert canonical(q,n)[0]==q and digest(q)==r['chart_sha256']
        assert digest(q) not in seen;seen.add(digest(q))
        path=HERE/f'{name}_{r["iteration"]:04}.model.json.gz'
        assert sha(path)==r['model_sha256']
        native=json.loads(gzip.open(path,'rt').read());assert all(sat(c,native) for c in clauses)
        assert all(native[m['q'][c][s]]==(q[c]==s) for c in range(len(q)) for s in range(len(q)))
        oracle=r['oracle'];assert oracle['chart_sha256']==digest(q) and oracle['rows_sha256']==digest(rows)
        assert oracle['log_sha256']==sha(HERE/(oracle['name']+'.log'))
        if n<=4:
            keys=[d for d in itertools.permutations(range(n)) if codec(rows,q,d,windows,n) is not None]
            assert (oracle['status']=='INFEASIBLE')==(not keys)
        if 'deck' in oracle:
            decoded=codec(rows,q,oracle['deck'],windows,n);assert decoded is not None
            assert decoded[0]==oracle['commands'];full+=1
        if 'native_dependent_chart_cut' in r:
            assert oracle['status']=='INFEASIBLE'
            cut=[-m['q'][c][s] for c,s in enumerate(q)];assert cut==r['native_dependent_chart_cut']
            assert all(sat(cut,v) for v in retained);clauses.append(cut)
    if receipt['key']:
        key=receipt['key'];decoded=codec(rows,key['chart'],key['deck'],windows,n)
        assert decoded is not None and decoded[0]==key['commands'] and full==1
    return dict(name=name,models=len(receipt['records']),physical_keys=full,true_assignments_retained=len(truths))

def main():
    result=json.loads((HERE/'result.json').read_bytes());pre=json.loads((HERE/'preflight.json').read_bytes())
    assert result['complete']
    for name,h in result['hashes'].items():assert sha(ROOT/name)==h
    assert sha(HERE/'order.py')==sha(ROOT/'experiments/pivot_orbit_order/run.py')
    old=(ROOT/'experiments/pair_lazy_physics/encoding.py').read_text()
    new=(HERE/'geometry.py').read_text()
    removed='    for c in set(row[0] for row in rows if row):\n        for s,p in enumerate(pairs):\n            if 0 in p:clauses.append([-q[c][s]])\n'
    added='    # Initial pivot is unknown in the whole-order formulation. The wrapper\n    # supplies one common pivot variable; fixing card0 here would invalidate\n    # the full card-renaming gauge.\n'
    assert new==old.replace(removed,added)
    lex_checks=0
    for e,a,b,z in itertools.product((False,True),repeat=4):
        constraints=[not e or a or not b,not z or e,not z or not a or b,not z or a or not b,
                     not e or not a or not b or z,not e or a or b or z]
        assert all(constraints)==((not e or a>=b) and z==(e and a==b));lex_checks+=1
    charts={tuple(canonical(q,4)[0]) for q in itertools.permutations(range(7))};assert len(charts)==210
    fixtures=json.loads((ROOT/'experiments/pair_lazy_physics/preflight.json').read_bytes())['tiny']
    tiny=[];count=0
    for f,r in zip(fixtures,pre['tiny'],strict=True):
        keys=[(q,d) for q in sorted(charts) for d in itertools.permutations(range(4)) if codec(f['rows'],q,d,f['windows'],4) is not None]
        assert len(keys)==r['oracle_keys'];count+=len(keys)
        tiny.append(phase(r['receipt'],f['rows'],f['windows'],keys))
    source=json.loads((HERE/'sources.json').read_bytes());known=[]
    windows=[(2,40,2,75,31),(6,58,8,59,32),(6,69,7,72,33),(0,34,1,34,16)]
    for s,k in zip(source,pre['known'],strict=True):
        q,p=canonical(s['chart'],13);assert q==k['canonical_chart'] and p==k['canonical_deck']
        m=master.build(s['rows'],windows);v=valuation(m,s['rows'],windows,q,p)
        assert all(sat(c,v) for c in m['clauses']);known.append(dict(seed=s['seed'],clauses=len(m['clauses'])))
    phases=[]
    for i,r in enumerate(result['phases']):
        assert i<len(source),'Actual audit must be explicitly added if controls succeed'
        k=pre['known'][i];phases.append(phase(r,source[i]['rows'],windows,[(k['canonical_chart'],k['canonical_deck'])]))
    failed=any(r['status']!='FULL_PHYSICAL_KEY' for r in result['phases'])
    if failed:assert result['actual_unrun']
    out=dict(status='PASS',lex_truth_assignments=lex_checks,canonical_tiny_charts=210,
             complete_tiny_physical_keys_retained=count,tiny=tiny,known=known,phases=phases,
             unknown_source_gate_passed=not failed,actual_unrun=result['actual_unrun'],
             result_sha256=sha(HERE/'result.json'),auditor_sha256=sha(Path(__file__)),
             scope='Independent codec/canonicalization/primary valuation/all native models/cut retention; CNF constructor reused, large native cuts not independently certified')
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='tiny'}))

if __name__=='__main__':main()
