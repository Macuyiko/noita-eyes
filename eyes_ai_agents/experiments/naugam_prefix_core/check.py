import collections,hashlib,itertools,json,pathlib,random,time
HERE=pathlib.Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def packed(o):return json.dumps(o,separators=(',',':')).encode()+b'\n'

def kernels(word,shared):
    m=len(word);active={tuple(range(m))};seen=set()
    for t,c in enumerate(shared):
        updated=set()
        for subset in active:
            heads={word[i][t]for i in subset}
            if t==0 or c in seen:
                if len(heads)==1:updated.add(subset)
            else:
                for h in heads:
                    kept=tuple(i for i in subset if word[i][t]==h)
                    if len(subset)-len(kept)<=1:updated.add(kept)
        assert updated
        active=updated;seen.add(c)
        assert any(len(s)>=max(1,m-len(seen)+1)for s in active)
    return active

def independent(rec):
    n,d,s,k,key,first=(rec[x]for x in ['n','d','s','k','key','first']);m=len(first)
    states=[]
    for h in first:
        loc={c:q for q,c in enumerate(key)};a=key[h];y=(h+d)%n;b=key[y];loc[a],loc[b]=y,h;states.append(loc)
    headers={key[h]for h in first};counts=[0]*5;repeats=0;dig=hashlib.sha256()
    def dfs(states,shared,words):
        nonlocal repeats
        clock=((len(shared)+1)*s)%n
        common=set(range(n))-headers
        for loc in states:common&={c for c,x in loc.items()if (x+clock)%n<k}
        for c in sorted(common):
            heads=[(loc[c]+clock)%n for loc in states];trace=shared+[c];word=[w+[h]for w,h in zip(words,heads)]
            kernels(word,trace)
            bound=max(1,m-len(set(trace))+1)
            assert max(collections.Counter(tuple(w)for w in word).values())>=bound
            dig.update(packed([trace,word]));counts[len(shared)]+=1;repeats+=c in shared
            if len(trace)<5:
                nxt=[]
                for loc in states:
                    loc=loc.copy();x=loc[c];y=(x+d)%n;other=next(label for label,q in loc.items()if q==y)
                    loc[c],loc[other]=y,x;nxt.append(loc)
                dfs(nxt,trace,word)
    dfs(states,[],[[]for _ in first])
    assert counts==rec['depth_counts']and repeats==rec['repeated_label_cases']and dig.hexdigest()==rec['trace_sha256']

def replay(n,d,s,read,words):
    rows=[]
    for word in words:
        state=list(range(n));row=[]
        for h in word:
            assert h in read;row.append(state[h]);q=(h+d)%n;state[h],state[q]=state[q],state[h]
            state=state[-s:]+state[:-s]if s else state
        rows.append(row)
    return rows

def main():
    start=time.perf_counter();result=json.loads((HERE/'result.json').read_bytes());assert result['status']=='PASS'
    for p,value in result['hashes'].items():assert sha(ROOT/p)==value,p
    expected=[]
    for n in [7,9,11,13]:
        k=n//2;roots=[list(range(n)),random.Random(889000+n).sample(range(n),n)]
        for delta in [k,k+1]:
            for s in range(n):
                for key in roots:
                    for m in (range(3,k+1)if n<13 else[6]):
                        for first in itertools.combinations(range(k),m):expected.append((n,(delta-s)%n,s,k,key,list(first)))
    assert len(expected)==len(result['cases'])
    for spec,rec in zip(expected,result['cases']):
        assert list(spec)==[rec[x]for x in ['n','d','s','k','key','first']]
        independent(rec)
    # These deliberately violate separate premises, not the theorem.
    read=[0,2,4,6,8];words=[[0,6,4],[2,6,8],[4,6,6]];rows=replay(11,9,3,read,words)
    assert rows==[[0,3,0],[2,3,0],[4,3,0]]
    assert not set(read)&{(q+9+3)%11 for q in read}
    assert max(collections.Counter(tuple(w[1:])for w in words).values())==1<2
    assert rows[0][2]in {row[0]for row in rows}
    words2=[[0,2],[1,1]];rows2=replay(5,4,2,[0,1,2],words2)
    assert rows2==[[0,4],[1,4]]and words2[0][1]!=words2[1][1]
    assert set([0,1,2])&{(q+4+2)%5 for q in [0,1,2]}
    raw=json.loads((ROOT/'data/corpus.json').read_bytes());panels=[raw['full'][n]for n in raw['names']]
    recorded=json.loads((HERE/'actual_groups.json').read_bytes());found=[]
    for end in range(2,max(map(len,panels))+1):
        unique=sorted({tuple(row[1:end])for row in panels if len(row)>=end})
        for word in unique:
            which=[i for i,row in enumerate(panels)if len(row)>=end and tuple(row[1:end])==word]
            labels={panels[i][0]for i in which};bound=len(which)-len(set(word))+1
            if len(which)<3 or len(labels)!=len(which)or labels&set(word)or bound<2:continue
            found.append(dict(panels=which,names=[raw['names'][i]for i in which],raw_interval=[1,end],
                shared_ciphertext=list(word),minimum_identical_head_words=bound,whole_word_extension=end>=4))
    assert found==recorded
    audit=dict(status='PASS',initial_cases=len(expected),all_trace_digests_equal=True,
        total_prefix_cases=sum(sum(r['depth_counts'])for r in result['cases']),
        repeated_label_cases=sum(r['repeated_label_cases']for r in result['cases']),
        negative_controls=2,actual_whole_word_groups=[r for r in recorded if r['whole_word_extension']],
        hashes={str(p.relative_to(ROOT)):sha(p)for p in[HERE/'check.py',HERE/'result.json',HERE/'actual_groups.json']})
    path=HERE/'audit.json'
    if path.exists():assert json.loads(path.read_bytes())==audit
    else:path.write_text(json.dumps(audit,indent=2)+'\n')
    print(json.dumps(dict(status='PASS',initial_cases=len(expected),prefix_cases=audit['total_prefix_cases'],seconds=time.perf_counter()-start)))
if __name__=='__main__':main()
