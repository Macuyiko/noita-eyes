import hashlib,itertools,json,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def packed(x):return json.dumps(x,separators=(',',':')).encode()+b'\n'
def digest(x):return hashlib.sha256(packed(x)).hexdigest()
def step(deck,h,d,s):
    a=deck[:];j=(h+d)%len(a);a[h],a[j]=a[j],a[h]
    return a[-s:]+a[:-s]

def trace(n,k,d,s,first,key,start):
    limit=(n-d-k+s)//s;assert limit>=1
    states=[step(key,h,d,s)for h in first];headers={key[h]for h in first}
    partner={key[(h+d)%n]for h in first};changed=headers|partner;origin={c:i for i,c in enumerate(key)}
    counts=[0]*limit;primary=[0]*limit;repeats=0;header_cases=0;dig=hashlib.sha256()
    def dfs(states,prefix,words):
        nonlocal repeats,header_cases
        common=set(states[0][:k])&set(states[1][:k])
        for code in sorted(common,key=origin.__getitem__):
            heads=[a.index(code)for a in states];word=[w+[h]for w,h in zip(words,heads)];shared=prefix+[code];t=len(shared)
            primary_ok=not set(shared)&headers
            if primary_ok:
                assert word[0]==word[1]and not set(shared)&partner,('PRIMARY',n,k,d,s,first,shared,word)
                primary[t-1]+=1
            assert word[0]==word[1],('SECONDARY',n,k,d,s,first,shared,word)
            if d:assert not set(shared)&changed,('ENDPOINT',n,k,d,s,first,shared,word)
            counts[t-1]+=1;repeats+=code in prefix;header_cases+=code in headers
            dig.update(packed([[origin[c]for c in shared],word]))
            if t<limit:dfs([step(a,h,d,s)for a,h in zip(states,heads)],shared,word)
    dfs(states,[],[[],[]]);assert time.perf_counter()-start<45
    return dict(depth_counts=counts,primary_depth_counts=primary,repeated_label_cases=repeats,header_label_cases=header_cases,trace_sha256=dig.hexdigest())

def replay(words,roots,param):
    n,d,s,k=param;rows=[];states=[]
    for w,key in zip(words,roots):
        a=key[:];row=[];trace=[a]
        for h in w:
            assert h<k;row.append(a[h]);a=step(a,h,d,s);trace.append(a)
        rows.append(row);states.append(trace)
    return rows,digest(states)

def controls():
    path=ROOT/'experiments/naugam_third_head_bound/opening_witnesses.json';cases=json.loads(path.read_bytes())['witnesses']
    w=next(w for w in cases if len({row[2]for row in w['words']})>1);words=[row[:3]for row in w['words']];parameter=w['parameter'];rows,h=replay(words,[w['key']]*len(words),parameter)
    assert parameter==[83,33,8,37]and len({row[0]for row in rows})==len(rows)
    assert len({row[1]for row in rows})==len({row[2]for row in rows})==1 and len({row[1]for row in words})==1 and len({row[2]for row in words})==2
    boundary=dict(tag='extending_horizon_by_one',parameter=parameter,key=w['key'],words=words,rows=rows,states_sha256=h,safe_raw_end=2)
    roots=[list(range(7)),[6,1,2,3,4,5,0]];words=[[0,0],[1,1]];parameter=[7,2,1,3];rows,h=replay(words,roots,parameter)
    assert rows==[[0,6],[1,6]]and len({row[1]for row in words})==2
    reset=dict(tag='different_initial_decks',parameter=parameter,keys=roots,words=words,rows=rows,states_sha256=h,safe_raw_end=3)
    return [boundary,reset]

def extract(raw,param):
    n,d,s,k=param;limit=(n-d-k+s)//s;rows=[raw['full'][name]for name in raw['names']];ties=set();forbids=set();returns=[]
    for a,b in itertools.combinations(range(len(rows)),2):
        assert rows[a][0]!=rows[b][0]
        for t in range(1,min(len(rows[a]),len(rows[b]),limit+1)):
            if rows[a][t]!=rows[b][t]:break
            c=rows[a][t];ties.add((a,b,t))
            for panel in [a,b]:
                forbids.add((panel,c))
                if c==rows[panel][0]:returns.append((a,b,t,panel,c))
    components=[]
    for t in range(1,limit+1):
        parent=list(range(len(rows)))
        def find(i):
            while parent[i]!=i:i=parent[i]
            return i
        for a,b,u in ties:
            if u==t:parent[find(b)]=find(a)
        groups={}
        for i in range(len(rows)):groups.setdefault(find(i),[]).append(i)
        components.extend(dict(raw=t,panels=g)for g in groups.values()if len(g)>1)
    return dict(parameter=param,safe_raw_interval=[1,limit+1],pair_cell_equalities=[list(r)for r in sorted(ties)],
        partner_exclusions=[list(r)for r in sorted(forbids)],header_return_contradictions=returns,components=components,
        star_cell_equalities=sum(len(g['panels'])-1 for g in components),conditional_only=True,actual_key_fitted=False)

def main():
    start=time.perf_counter();assert not(HERE/'result.json').exists();corpus=ROOT/'data/corpus.json'
    assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    raw=json.loads(corpus.read_bytes());assert sum(len(raw['full'][name])for name in raw['names'])==1036
    cases=[];roots={}
    for n in [5,7,9,11]:
        roots[str(n)]=[list(range(n)),list(reversed(range(n)))];before=len(cases)
        for k in range(2,n//2+1):
            for delta in range(k,n-k+1):
                for s in range(1,delta+1):
                    d=delta-s
                    for first in itertools.combinations(range(k),2):
                        one=trace(n,k,d,s,first,roots[str(n)][0],start);other=trace(n,k,d,s,first,roots[str(n)][1],start);assert one==other
                        cases.append(dict(n=n,k=k,d=d,s=s,first=list(first),**one))
        print('N',n,'configs',len(cases)-before,'prefixes',sum(sum(r['depth_counts'])for r in cases if r['n']==n),flush=True)
    negative=controls();extraction=extract(raw,[83,35,2,37]);(HERE/'actual_consequences.json').write_text(json.dumps(extraction,indent=2)+'\n')
    paths=[HERE/'PLAN.md',HERE/'run.py',corpus,ROOT/'experiments/naugam_third_head_bound/opening_witnesses.json',HERE/'actual_consequences.json']
    result=dict(status='PASS',primary_claim=True,secondary_claim=True,cases=cases,source_roots=roots,
        source_key_hashes={n:[digest(key)for key in keys]for n,keys in roots.items()},negative_controls=negative,
        physical_prefix_cases=sum(sum(r['depth_counts'])for r in cases),primary_cases=sum(sum(r['primary_depth_counts'])for r in cases),
        label_equivariance='entire reverse-labelled-root trace matches canonical identity-root trace',seconds=time.perf_counter()-start,
        coordinate_convention='zero-based/header-inclusive/half-open',hashes={str(p.relative_to(ROOT)):sha(p)for p in paths})
    assert result['seconds']<45;(HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n');print('PASS',result['physical_prefix_cases'],result['seconds'],flush=True)
if __name__=='__main__':main()
