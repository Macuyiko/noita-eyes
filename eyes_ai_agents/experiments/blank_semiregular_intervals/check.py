import gzip
import hashlib
import itertools
import json
import math
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
WORDS=[(2,40,2,75,31),(6,58,8,59,32),(6,69,7,72,33)]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def trace(rows):
    result=[]
    for row in rows:
        board=[-1]+list(range(83));blank=0;steps=[]
        for eye in row:
            target=board.index(eye);steps.append([blank,target]);board[blank],board[target]=board[target],board[blank];blank=target
        result.append(steps)
    return result

def allowed_periods(edges,n):
    m={};back={}
    for a,b in edges:
        if a in m and m[a]!=b:return []
        if b in back and back[b]!=a:return []
        m[a]=b;back[b]=a
    allowed=[]
    for d in range(1,n+1):
        if n%d:continue
        valid=True
        for start in set(m)|set(m.values()):
            v=start
            for step in range(1,d+1):
                if v not in m:break
                v=m[v]
                if v==start:
                    if step!=d:valid=False
                    break
                if step==d:valid=False
            if not valid:break
        if valid:allowed.append(d)
    return allowed

def certificate(proof,edges,n):
    present=set(edges)
    if proof['kind']=='NONFUNCTION':
        a,b=proof['edges'];assert a[0]==b[0]and a[1]!=b[1]and tuple(a)in present and tuple(b)in present;return set(map(tuple,proof['edges']))
    if proof['kind']=='NONINJECTIVE':
        a,b=proof['edges'];assert a[1]==b[1]and a[0]!=b[0]and tuple(a)in present and tuple(b)in present;return set(map(tuple,proof['edges']))
    cycles=proof['cycles']if'cycles'in proof else[proof['cycle']];required=set()
    for cycle in cycles:
        assert cycle and len(cycle)==len(set(cycle))
        required.update(zip(cycle,cycle[1:]+cycle[:1]))
    if proof['kind']=='MIXED_PERIODS':assert len({len(c)for c in cycles})>1
    elif proof['kind']=='PERIOD_NOT_DIVISOR':assert n%len(cycles[0])and proof['ambient']==n
    elif proof['kind']=='PERIOD_PATH':
        path=proof['path'];assert len(path)==len(cycles[0])+1 and len(path)==len(set(path));required.update(zip(path,path[1:]))
    else:raise AssertionError(proof['kind'])
    assert required<=present;return required

def edge_list(history,h,wi,s,e):
    a,u,b,v,n=WORDS[wi];return[(history[a][u-h+j][phase],history[b][v-h+j][phase])for j in range(s,e)for phase in [0,1]]

def main():
    r=json.loads((HERE/'result.json').read_bytes())
    for path,h in r['hashes'].items():assert sha(ROOT/path)==h
    assert r['words_raw']==list(map(list,WORDS))
    data=json.loads((ROOT/'data/corpus.json').read_bytes());rows=[data['full'][n]for n in data['names']];assert sum(map(len,rows))==1036
    histories={h:trace([row[h:]for row in rows])for h in range(3)}
    cases=json.loads(gzip.decompress((HERE/'cases.json.gz').read_bytes()));assert len(cases)==4755
    expected={(h,w,s,e)for h in range(3)for w,word in enumerate(WORDS)for s in range(word[4])for e in range(s+1,word[4]+1)}
    assert {(x['offset'],x['word'],x['start'],x['end'])for x in cases}==expected
    bad=0
    for c in cases:
        h,w,s,e=c['offset'],c['word'],c['start'],c['end'];edges=edge_list(histories[h],h,w,s,e)
        assert bool(c['proof'])==(not allowed_periods(edges,84))
        if c['proof']:
            bad+=1;required=certificate(c['proof'],edges,84);a,u,b,v,n=WORDS[w]
            assert {tuple(x['edge'])for x in c['edge_occurrences']}==required
            for witness in c['edge_occurrences']:
                left,right,phase=witness['raw'];assert phase in [0,1]and left-u==right-v and s<=left-u<e
                assert witness['edge']==[histories[h][a][left-h][phase],histories[h][b][right-h][phase]]
    totals=[]
    for h in range(3):
        total=0
        for w,word in enumerate(WORDS):
            rec=next(x for x in r['summary']if x['offset']==h and x['word']==w)
            cs=[c for c in cases if c['offset']==h and c['word']==w];bads=[c for c in cs if c['proof']]
            assert len(cs)==rec['intervals']and len(bads)==rec['bad_intervals']
            assert rec['single_bad_equalities']==[c['start']for c in bads if c['end']-c['start']==1]
            shortest=min(bads,key=lambda c:(c['end']-c['start'],c['start']))if bads else None;assert rec['shortest_certificate']==shortest
            hit=rec['hitting'];points=hit['points'];pack=hit['disjoint_bad_intervals'];intervals={(c['start'],c['end'])for c in bads}
            assert all(any(s<=p<e for p in points)for s,e in intervals)
            assert all(tuple(q)in intervals for q in pack)and all(a[1]<=b[0]for a,b in zip(pack,pack[1:]))
            assert len(points)==len(pack)==hit['minimum_for_recorded_clauses'];total+=len(points)
        totals.append(total)
    assert totals==[3,3,3]
    sourcepath=ROOT/'experiments/blank_policy_one_error/sources.json';sources=json.loads(sourcepath.read_bytes());control_intervals=0;physical=0
    for s in sources:
        h=s['offset'];q=[0]+[s['initial'].index(c)for c in range(83)];history=trace(s['rows'])
        for row,word in zip(s['rows'],s['inputs']):
            pos={c:i for i,c in enumerate(s['initial'])};blank=0
            for c,d in zip(row,word):
                assert pos[c]==(blank+d)%84;pos[c],blank=blank,pos[c];pos[-1]=blank;physical+=1
        for wi,(a,u,b,v,n)in enumerate(WORDS):
            for start in range(n):
                for end in range(start+1,n+1):
                    es=edge_list(history,h,wi,start,end);x,y=es[0];delta=(q[y]-q[x])%84
                    assert all((q[b]-q[a])%84==delta for a,b in es)
                    assert 84//math.gcd(delta,84)in allowed_periods(es,84);control_intervals+=1
        rec=next(x for x in r['controls']if x['offset']==h);assert rec==dict(offset=h,intervals=1585,no_defects=True)
    # Independent finite extension oracle checks the necessary-period filter.
    positives=partials=negative=0
    for n in range(3,7):
        uniform=[]
        for p in itertools.permutations(range(n)):
            lengths=[];seen=set()
            for root in range(n):
                if root in seen:continue
                x=root;length=0
                while x not in seen:seen.add(x);length+=1;x=p[x]
                lengths.append(length)
            if len(set(lengths))==1:
                uniform.append(p)
                for mask in range(1<<n):
                    assert lengths[0]in allowed_periods([(i,p[i])for i in range(n)if mask>>i&1],n);positives+=1
        if n<=4:
            for size in range(n+1):
                for domain in itertools.combinations(range(n),size):
                    for image in itertools.permutations(range(n),size):
                        es=list(zip(domain,image));partials+=1
                        if not allowed_periods(es,n):assert not any(all(p[a]==b for a,b in es)for p in uniform);negative+=1
    assert r['preflight']==dict(uniform_permutation_restrictions=positives,partial_maps=partials,certified_negatives=negative)
    audit=dict(status='PASS',actual_intervals=len(cases),bad_interval_certificates=bad,
        minimum_for_interval_clauses_by_frame=totals,source_intervals=control_intervals,physical_source_cells=physical,
        finite_positive_restrictions=positives,finite_partial_maps=partials,finite_negatives=negative,
        result_hash=sha(HERE/'result.json'),checker_hash=sha(Path(__file__)))
    (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n');print(json.dumps(audit,indent=2))

if __name__=='__main__':main()
