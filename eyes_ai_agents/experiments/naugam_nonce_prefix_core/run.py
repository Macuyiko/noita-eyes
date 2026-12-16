import collections,hashlib,itertools,json,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def packed(x):return json.dumps(x,separators=(',',':')).encode()+b'\n'
def digest(x):return hashlib.sha256(packed(x)).hexdigest()
def step(deck,h,d,s):
    a=deck[:];j=(h+d)%len(a);a[h],a[j]=a[j],a[h]
    return a[-s:]+a[:-s]if s else a

def witness(words,prefix):
    alive=list(range(len(words)));seen=set();answer=[]
    for t,code in enumerate(prefix):
        counts=collections.Counter(words[i][t]for i in alive);main=min(counts,key=lambda h:(-counts[h],h));keep=[i for i in alive if words[i][t]==main]
        assert len(alive)-len(keep)<=int(code not in seen)and keep
        seen.add(code);assert len(keep)>=max(1,len(words)-len(seen))
        assert all(words[i][:t+1]==words[keep[0]][:t+1]for i in keep)
        answer.append(dict(main=main,alive=keep,deaths=sorted(set(alive)-set(keep))));alive=keep
    return answer

def finite(n,d,s,k,first,key,start):
    states=[step(key,h,d,s)for h in first];headers={key[h]for h in first};origin={c:i for i,c in enumerate(key)}
    counts=[0]*4;repeats=0;first_outlier=0;dig=hashlib.sha256()
    def dfs(states,prefix,words):
        nonlocal repeats,first_outlier
        common=set.intersection(*[set(a[:k])for a in states])-headers
        for c in sorted(common,key=origin.__getitem__):
            heads=[a.index(c)for a in states];word=[w+[h]for w,h in zip(words,heads)];shared=prefix+[c]
            witness(word,shared);t=len(shared);counts[t-1]+=1;repeats+=c in prefix
            if t==1:first_outlier+=len(set(heads))>1
            dig.update(packed([[origin[c]for c in shared],word]))
            if t<4:dfs([step(a,h,d,s)for a,h in zip(states,heads)],shared,word)
    dfs(states,[],[[]for _ in first]);assert time.perf_counter()-start<90
    return dict(depth_counts=counts,repeated_label_cases=repeats,first_body_outlier_cases=first_outlier,trace_sha256=dig.hexdigest())

def replay(words,keys,param):
    n,d,s,k=param;rows=[];traces=[]
    for word,key in zip(words,keys):
        a=key[:];row=[];trace=[a]
        for t,h in enumerate(word):
            assert 0<=h<(n if t==0 else k);row.append(a[h]);a=step(a,h,d,s);trace.append(a)
        rows.append(row);traces.append(trace)
    return rows,digest(traces)

def sharp(raw,two):
    headers=[raw['full'][name][0]for name in raw['names']];first=list(range(37,44 if two else 45))+([81,82]if two else[82]);assert len(first)==9
    key=[None]*83
    for h,c in zip(first,headers):key[h]=c
    key[35]=66
    if two:key[34]=5
    values=sorted(set(range(83))-{c for c in key if c is not None})
    for i,c in zip([i for i,c in enumerate(key)if c is None],values):key[i]=c
    width=3 if two else 2;words=[[h]+[36]*(width-1)for h in first];words[-1][1]=0
    if two:words[-2][2]=0
    param=[83,36,1,37];rows,trace=replay(words,[key]*9,param)
    assert rows==[raw['full'][name][:width]for name in raw['names']]
    body=[w[1:]for w in words];prefix=rows[0][1:];aux=witness(body,prefix)
    largest=max(collections.Counter(tuple(w)for w in body).values());assert largest==9-len(set(prefix))==len(aux[-1]['alive'])
    assert largest<9-len(set(prefix))+1
    return dict(tag='sharp_two_body_cells'if two else'sharp_first_body_cell',parameter=param,key=key,key_sha256=digest(key),words=words,rows=rows,
        states_sha256=trace,maximal_witness=aux,largest_whole_word_class=largest,actual_raw_interval_fitted=[0,width],
        actual_cells_fitted=9*width,full1036_replay_claimed=False)

def controls():
    specs=[dict(tag='nonce_label_in_body_prefix',parameter=[11,9,7,5],keys=[list(range(11))]*3,words=[[6,0],[8,4],[0,2]]),
        dict(tag='different_roots',parameter=[7,2,1,3],keys=[list(range(7)),[6,1,2,3,4,5,0],[0,6,2,3,4,5,1]],words=[[0,0],[1,1],[2,2]]),
        dict(tag='duplicate_nonces',parameter=[7,2,1,3],keys=[list(range(7))]*4,words=[[6,0],[6,0],[3,2],[3,2]])]
    for rec in specs:
        rows,trace=replay(rec['words'],rec['keys'],rec['parameter']);rec.update(rows=rows,states_sha256=trace,key_sha256=[digest(key)for key in rec['keys']])
        assert len({row[1]for row in rows})==1
        largest=max(collections.Counter(w[1]for w in rec['words']).values());assert largest<len(rows)-1
    assert specs[0]['rows']==[[6,6],[8,6],[0,6]]
    assert specs[1]['rows']==[[0,6],[1,6],[2,6]]
    assert specs[2]['rows']==[[6,1],[6,1],[3,1],[3,1]]
    return specs

def blocks(raw):
    rows=[raw['full'][n]for n in raw['names']];result={}
    for length in range(1,max(map(len,rows))):
        grouped=collections.defaultdict(list)
        for i,row in enumerate(rows):
            if len(row)>length:grouped[tuple(row[1:length+1])].append(i)
        for word,panels in sorted(grouped.items()):
            headers={rows[i][0]for i in panels}
            if len(panels)<3 or len(headers)!=len(panels)or headers&set(word)or len(panels)-len(set(word))<2:continue
            seen=set();bounds=[]
            for c in word:seen.add(c);bounds.append(max(1,len(panels)-len(seen)))
            result[tuple(panels)]=dict(panels=panels,prefix=list(word),raw_interval=[1,length+1],bounds=bounds)
    return [result[key]for key in sorted(result)]

def main():
    start=time.perf_counter();assert not(HERE/'result.json').exists();corpus=ROOT/'data/corpus.json'
    assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    raw=json.loads(corpus.read_bytes());assert sum(len(raw['full'][n])for n in raw['names'])==1036
    cases=[];roots={}
    for n,k,group_sizes in [(5,2,[3,4]),(7,3,[3,4]),(9,4,[3])]:
        keys=[list(range(n)),list(reversed(range(n)))];roots[str(n)]=keys;before=len(cases)
        for d,s in itertools.product(range(n),repeat=2):
            for m in group_sizes:
                for first in itertools.combinations(range(n),m):
                    a=finite(n,d,s,k,first,keys[0],start);b=finite(n,d,s,k,first,keys[1],start);assert a==b
                    cases.append(dict(n=n,d=d,s=s,k=k,first=list(first),**a))
        print('N',n,'configs',len(cases)-before,'prefixes',sum(sum(r['depth_counts'])for r in cases if r['n']==n),flush=True)
    fixtures=[sharp(raw,False),sharp(raw,True)];negative=controls();derived=blocks(raw)
    assert len(derived)==2 and derived[0]['bounds']==[8,7]and derived[1]['bounds']==[5,4,3,2]
    (HERE/'actual_blocks.json').write_text(json.dumps(derived,indent=2)+'\n')
    paths=[HERE/'PLAN.md',HERE/'run.py',corpus,HERE/'actual_blocks.json']
    result=dict(status='PASS',cases=cases,source_roots=roots,source_key_hashes={n:[digest(key)for key in keys]for n,keys in roots.items()},sharp83=fixtures,negative_controls=negative,
        canonical_prefix_cases=sum(sum(r['depth_counts'])for r in cases),repeated_label_cases=sum(r['repeated_label_cases']for r in cases),
        first_body_outlier_cases=sum(r['first_body_outlier_cases']for r in cases),coordinates='zero-based/header-inclusive/half-open',actual_corpus_loaded=1036,
        full_actual_key_fitted=False,seconds=time.perf_counter()-start,hashes={str(p.relative_to(ROOT)):sha(p)for p in paths})
    assert result['seconds']<90;(HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n');print('PASS',result['canonical_prefix_cases'],result['seconds'],flush=True)
if __name__=='__main__':main()
