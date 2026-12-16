import hashlib,itertools,json,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def packed(x):return json.dumps(x,separators=(',',':')).encode()+b'\n'

def update(loc,code,d,n):
    a=loc[code];b=(a+d)%n;other=next(c for c,x in loc.items()if x==b)
    out=loc.copy();out[code],out[other]=b,a
    return out

def one(n,k,d,s,first,key,start):
    limit=0
    while (k-1+d)+(limit+1)*s<n:limit+=1
    positions=[update({c:i for i,c in enumerate(key)},key[h],d,n)for h in first]
    changed={c for c in key if positions[0][c]!=positions[1][c]};headers={key[h]for h in first};partners={key[h+d]for h in first}
    canon={c:i for i,c in enumerate(key)};counts=[0]*limit;primary=[0]*limit;repeats=0;inheaders=0;dig=hashlib.sha256()
    def visit(positions,labels,words):
        nonlocal repeats,inheaders
        t=len(labels)+1;clock=t*s%n
        allowed={c for c in key if all((p[c]+clock)%n<k for p in positions)}
        for code in sorted(allowed,key=canon.__getitem__):
            heads=[(p[code]+clock)%n for p in positions];headwords=[w+[h]for w,h in zip(words,heads)];prefix=labels+[code]
            assert heads[0]==heads[1]and headwords[0]==headwords[1]
            assert code not in changed
            if not headers.intersection(prefix):
                primary[t-1]+=1;assert not partners.intersection(prefix)
            counts[t-1]+=1;repeats+=code in labels;inheaders+=code in headers
            dig.update(packed([[canon[c]for c in prefix],headwords]))
            if t<limit:visit([update(p,code,d,n)for p in positions],prefix,headwords)
    visit(positions,[],[[],[]]);assert time.perf_counter()-start<45
    return dict(depth_counts=counts,primary_depth_counts=primary,repeated_label_cases=repeats,header_label_cases=inheaders,trace_sha256=dig.hexdigest())

def control_replay(words,keys,parameter):
    n,d,s,k=parameter;rows=[];traces=[]
    for word,key in zip(words,keys):
        loc={c:i for i,c in enumerate(key)};row=[];trace=[key]
        for t,h in enumerate(word):
            assert 0<=h<k;label=next(c for c,x in loc.items()if (x+t*s)%n==h);row.append(label);loc=update(loc,label,d,n)
            deck=[None]*n
            for c,x in loc.items():deck[(x+(t+1)*s)%n]=c
            trace.append(deck)
        rows.append(row);traces.append(trace)
    return rows,hashlib.sha256(packed(traces)).hexdigest()

def consequences(raw):
    rows=[raw['full'][n]for n in raw['names']];ties=[];forbids=set();returns=[];limit=0
    while 36+35+(limit+1)*2<83:limit+=1
    for a in range(len(rows)):
        for b in range(a+1,len(rows)):
            t=1
            while t<=limit and rows[a][t]==rows[b][t]:
                ties.append([a,b,t]);code=rows[a][t]
                for panel in [a,b]:
                    forbids.add((panel,code))
                    if rows[panel][0]==code:returns.append([a,b,t,panel,code])
                t+=1
    groups=[]
    for t in range(1,limit+1):
        pending=set(range(len(rows)));adj={i:set()for i in pending}
        for a,b,u in ties:
            if u==t:adj[a].add(b);adj[b].add(a)
        while pending:
            root=min(pending);seen=set();todo=[root]
            while todo:
                i=todo.pop()
                if i in seen:continue
                seen.add(i);todo.extend(adj[i]-seen)
            pending-=seen
            if len(seen)>1:groups.append(dict(raw=t,panels=sorted(seen)))
    return dict(parameter=[83,35,2,37],safe_raw_interval=[1,limit+1],pair_cell_equalities=sorted(ties),
        partner_exclusions=[list(x)for x in sorted(forbids)],header_return_contradictions=returns,components=groups,
        star_cell_equalities=sum(len(g['panels'])-1 for g in groups),conditional_only=True,actual_key_fitted=False)

def main():
    start=time.perf_counter();result=json.loads((HERE/'result.json').read_bytes());assert result['status']=='PASS'
    for p,v in result['hashes'].items():assert sha(ROOT/p)==v,p
    records={(r['n'],r['k'],r['d'],r['s'],tuple(r['first'])):r for r in result['cases']};assert len(records)==len(result['cases'])
    count=0;total=0
    for n in [5,7,9,11]:
        keys=[list(range(n)),list(reversed(range(n)))];assert result['source_roots'][str(n)]==keys
        assert result['source_key_hashes'][str(n)]==[hashlib.sha256(packed(key)).hexdigest()for key in keys]
        for k in range(2,n//2+1):
            for d in range(n):
                for s in range(1,n):
                    if not k<=d+s<=n-k:continue
                    for first in itertools.combinations(range(k),2):
                        spec=(n,k,d,s,first);rec=records.pop(spec);expected=one(n,k,d,s,first,keys[0],start)
                        assert expected==one(n,k,d,s,first,keys[1],start)
                        for field,value in expected.items():assert rec[field]==value,(spec,field)
                        count+=1;total+=sum(expected['depth_counts'])
    assert not records and count==len(result['cases'])and total==result['physical_prefix_cases']
    for control in result['negative_controls']:
        keys=control.get('keys',[control.get('key')]*len(control['words']));rows,trace=control_replay(control['words'],keys,control['parameter'])
        assert rows==control['rows']and trace==control['states_sha256']
        if control['tag']=='extending_horizon_by_one':
            n,d,s,k=control['parameter'];T=1
            while k-1+d+T*s<n:T+=1
            assert T==2 and control['safe_raw_end']==T and len({word[T]for word in control['words']})==2
        else:
            assert keys[0]!=keys[1]and rows==[[0,6],[1,6]]and [w[1]for w in control['words']]==[0,1]
    correction=json.loads((HERE/'coordinate_correction.json').read_bytes());f=correction['failure'];words=[[a]+w for a,w in zip(f['first'],f['postheader_heads'])]
    rows,_=control_replay(words,[list(range(5))]*2,[5,1,1,2]);assert [r[1:]for r in rows]==[f['shared']]*2
    assert f['first_mismatch_raw']==f['T']==3
    raw=json.loads((ROOT/'data/corpus.json').read_bytes());assert sum(len(raw['full'][n])for n in raw['names'])==1036
    extracted=json.loads((HERE/'actual_consequences.json').read_bytes());assert consequences(raw)==extracted
    assert not extracted['header_return_contradictions']and len(extracted['pair_cell_equalities'])==126 and extracted['star_cell_equalities']==37
    assert len(extracted['partner_exclusions'])==45
    paths=[HERE/name for name in ['PLAN.md','run.py','check.py','result.json','coordinate_correction.json','run_before_horizon_bound_fix.py','actual_consequences.json']]
    report=dict(status='PASS',configurations=count,canonical_prefix_cases=total,physical_prefix_replays=2*total,
        full_safe_horizons=True,both_frozen_claims_pass=True,primary_prefix_cases=result['primary_cases'],repeated_label_cases=sum(r['repeated_label_cases']for r in result['cases']),
        all_header_labels_enumerated_not_filtered=True,negative_controls=2,actual_conditional_pair_cells=126,actual_conditional_star_cells=37,actual_partner_exclusions=45,
        actual_fitted=False,seconds=time.perf_counter()-start,hashes={str(p.relative_to(ROOT)):sha(p)for p in paths})
    assert report['seconds']<45 and not(HERE/'audit.json').exists();(HERE/'audit.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
if __name__=='__main__':main()
