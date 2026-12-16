import hashlib,itertools,json,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def packed(x):return json.dumps(x,separators=(',',':')).encode()+b'\n'
def digest(x):return hashlib.sha256(packed(x)).hexdigest()

def move(loc,code,d,n):
    old=loc[code];other_position=(old+d)%n;other=next(c for c,x in loc.items()if x==other_position)
    after=loc.copy();after[code],after[other]=other_position,old
    return after

def next_masks(masks,heads,budget):
    result=set()
    for current in masks:
        groups={}
        for i,h in enumerate(heads):
            if current>>i&1:groups[h]=groups.get(h,0)|(1<<i)
        for keep in groups.values():
            if (current^keep).bit_count()<=budget:result.add(keep)
    return result

def finite(rec,key,start):
    n,d,s,k,first=(rec[x]for x in ['n','d','s','k','first']);m=len(first);headers={key[h]for h in first};origin={c:i for i,c in enumerate(key)}
    initial=[move({c:i for i,c in enumerate(key)},key[h],d,n)for h in first]
    counts=[0]*4;repeats=0;outliers=0;dig=hashlib.sha256()
    def walk(positions,labels,words,masks):
        nonlocal repeats,outliers
        t=len(labels)+1;clock=t*s%n
        allowed=[c for c in key if c not in headers and all((p[c]+clock)%n<k for p in positions)]
        for code in sorted(allowed,key=origin.__getitem__):
            heads=[(p[code]+clock)%n for p in positions];prefix=labels+[code];word=[w+[h]for w,h in zip(words,heads)]
            active=next_masks(masks,heads,int(code not in labels));assert active
            for mask in active:
                assert mask.bit_count()>=max(1,m-len(set(prefix)))
                assert len({tuple(word[i])for i in range(m)if mask>>i&1})==1
            counts[t-1]+=1;repeats+=code in labels;outliers+=t==1 and len(set(heads))>1
            dig.update(packed([[origin[c]for c in prefix],word]))
            if t<4:walk([move(p,code,d,n)for p in positions],prefix,word,active)
    walk(initial,[],[[]for _ in first],{(1<<m)-1});assert time.perf_counter()-start<90
    return dict(depth_counts=counts,repeated_label_cases=repeats,first_body_outlier_cases=outliers,trace_sha256=dig.hexdigest())

def replay(words,keys,param):
    n,d,s,k=param;rows=[];traces=[]
    for word,key in zip(words,keys):
        assert sorted(key)==list(range(n));loc={c:i for i,c in enumerate(key)};row=[];trace=[key]
        for t,h in enumerate(word):
            assert 0<=h<(n if t==0 else k)
            code=next(c for c,x in loc.items()if (x+t*s)%n==h);row.append(code);loc=move(loc,code,d,n);deck=[None]*n
            for c,x in loc.items():deck[(x+(t+1)*s)%n]=c
            trace.append(deck)
        rows.append(row);traces.append(trace)
    return rows,digest(traces)

def blocks(raw):
    rows=[raw['full'][name]for name in raw['names']];answer={}
    for length in range(1,max(map(len,rows))):
        seen_groups=set()
        for row in rows:
            if len(row)<=length:continue
            prefix=row[1:length+1];panels=tuple(i for i,r in enumerate(rows)if len(r)>length and r[1:length+1]==prefix)
            if panels in seen_groups:continue
            seen_groups.add(panels);nonce={rows[i][0]for i in panels}
            if len(panels)<3 or len(nonce)!=len(panels)or nonce.intersection(prefix)or len(set(prefix))>len(panels)-2:continue
            bounds=[max(1,len(panels)-len(set(prefix[:j])))for j in range(1,length+1)]
            answer[panels]=dict(panels=list(panels),prefix=prefix,raw_interval=[1,length+1],bounds=bounds)
    return [answer[key]for key in sorted(answer)]

def main():
    start=time.perf_counter();r=json.loads((HERE/'result.json').read_bytes());assert r['status']=='PASS'
    for p,v in r['hashes'].items():assert sha(ROOT/p)==v,p
    records={(rec['n'],rec['d'],rec['s'],tuple(rec['first'])):rec for rec in r['cases']};assert len(records)==len(r['cases']);count=0;total=0
    for n in [5,7,9]:
        k=n//2;keys=[list(range(n)),list(reversed(range(n)))];assert r['source_roots'][str(n)]==keys and r['source_key_hashes'][str(n)]==[digest(key)for key in keys]
        for m in ([3]if n==9 else[3,4]):
            for first in itertools.combinations(range(n),m):
                for s in range(n):
                    for d in range(n):
                        rec=records.pop((n,d,s,first));assert rec['k']==k
                        a=finite(rec,keys[0],start);b=finite(rec,keys[1],start);assert a==b
                        for field,value in a.items():assert rec[field]==value,field
                        count+=1;total+=sum(a['depth_counts'])
    assert not records and total==r['canonical_prefix_cases']and count==10609
    raw=json.loads((ROOT/'data/corpus.json').read_bytes());assert sum(len(raw['full'][n])for n in raw['names'])==1036
    for index,rec in enumerate(r['sharp83']):
        width=index+2;rows,trace=replay(rec['words'],[rec['key']]*9,rec['parameter'])
        assert rows==rec['rows']==[raw['full'][name][:width]for name in raw['names']]and trace==rec['states_sha256']and digest(rec['key'])==rec['key_sha256']
        assert rec['actual_cells_fitted']==9*width and rec['actual_raw_interval_fitted']==[0,width]and not rec['full1036_replay_claimed']
        prefix=rows[0][1:];masks={(1<<9)-1}
        for t,c in enumerate(prefix):
            masks=next_masks(masks,[w[t+1]for w in rec['words']],int(c not in prefix[:t]));assert masks
            aux=rec['maximal_witness'][t];keep=set(aux['alive']);assert keep and len(keep)==9-len(set(prefix[:t+1]))
            assert all(rec['words'][i][1:t+2]==rec['words'][next(iter(keep))][1:t+2]for i in keep)
        largest=max(sum(w[1:]==word[1:]for w in rec['words'])for word in rec['words'])
        assert largest==rec['largest_whole_word_class']==9-len(set(prefix))
        assert all(w[0]>=37 for w in rec['words'])and len({w[1]for w in rec['words']})==2
    for c in r['negative_controls']:
        rows,trace=replay(c['words'],c['keys'],c['parameter']);assert rows==c['rows']and trace==c['states_sha256']and c['key_sha256']==[digest(key)for key in c['keys']]
        nonce=[row[0]for row in rows];body=rows[0][1];assert all(row[1]==body for row in rows)
        assert not next_masks({(1<<len(rows))-1},[w[1]for w in c['words']],1)
        n,d,s,k=c['parameter'];assert k<=(d+s)%n<=n-k
        same_roots=len({tuple(key)for key in c['keys']})==1;unique_nonces=len(set(nonce))==len(nonce);nonheader=body not in nonce
        if c['tag']=='nonce_label_in_body_prefix':assert same_roots and unique_nonces and not nonheader
        elif c['tag']=='different_roots':assert not same_roots and unique_nonces and nonheader
        else:assert same_roots and not unique_nonces and nonheader
    derived=json.loads((HERE/'actual_blocks.json').read_bytes());assert blocks(raw)==derived and len(derived)==2
    assert [b['bounds']for b in derived]==[[8,7],[5,4,3,2]]
    files=[HERE/name for name in ['PLAN.md','run.py','check.py','result.json','actual_blocks.json','setup_correction.json','run_before_syntax_fix.py']]
    audit=dict(status='PASS',configurations=count,canonical_prefixes=total,physical_prefix_replays=2*total,repeated_label_cases=r['repeated_label_cases'],first_body_outlier_cases=r['first_body_outlier_cases'],
        sharp83_largest_classes=[8,7],actual_prefix_fixture_cells=[18,27],full_actual_key_fitted=False,negative_controls=3,actual_blocks=derived,seconds=time.perf_counter()-start,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in files})
    assert audit['seconds']<90 and not(HERE/'audit.json').exists();(HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n');print(json.dumps({key:value for key,value in audit.items()if key!='hashes'}))
if __name__=='__main__':main()
