import collections,hashlib,itertools,json,pathlib,random,time
HERE=pathlib.Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(name,o):(HERE/name).write_text(json.dumps(o,indent=2)+'\n')
def packed(o):return json.dumps(o,separators=(',',':')).encode()+b'\n'
def step(deck,h,d,s):
    out=deck.copy();q=(h+d)%len(deck);out[h],out[q]=out[q],out[h]
    return out[-s:]+out[:-s]if s else out

def explore(n,d,s,k,key,first):
    states=[step(key,h,d,s)for h in first];headers={key[h]for h in first};m=len(first)
    digest=hashlib.sha256();counts=[0]*5;repeats=0;minimum=10**9
    def dfs(states,shared,words,alive):
        nonlocal repeats,minimum
        common=set.intersection(*[{deck[h]for h in range(k)}for deck in states])-headers
        for c in sorted(common):
            heads=[deck.index(c)for deck in states];frequencies=collections.Counter(heads[i]for i in alive)
            main=min(frequencies,key=lambda h:(-frequencies[h],h));newalive=[i for i in alive if heads[i]==main]
            loss=len(alive)-len(newalive)
            assert loss<=int(bool(shared)and c not in shared)
            trace=shared+[c];word=[w+[h]for w,h in zip(words,heads)]
            bound=max(1,m-max(0,len(set(trace))-1));assert len(newalive)>=bound
            assert len({tuple(word[i])for i in newalive})==1
            assert max(collections.Counter(tuple(w)for w in word).values())>=bound
            counts[len(shared)]+=1;repeats+=c in shared;minimum=min(minimum,len(newalive))
            digest.update(packed([trace,word]))
            if len(trace)<5:dfs([step(deck,h,d,s)for deck,h in zip(states,heads)],trace,word,newalive)
    dfs(states,[],[[]for _ in first],list(range(m)))
    return dict(depth_counts=counts,repeated_label_cases=repeats,minimum_core=minimum if sum(counts)else None,trace_sha256=digest.hexdigest())

def groups(rows,names):
    result=[]
    for depth in range(1,max(map(len,rows))):
        buckets=collections.defaultdict(list)
        for i,row in enumerate(rows):
            if len(row)>depth:buckets[tuple(row[1:depth+1])].append(i)
        for prefix,panels in sorted(buckets.items()):
            headers={rows[i][0]for i in panels}
            if len(panels)<3 or len(headers)!=len(panels)or headers&set(prefix):continue
            bound=max(1,len(panels)-len(set(prefix))+1)
            if bound>=2:result.append(dict(panels=panels,names=[names[i]for i in panels],raw_interval=[1,depth+1],
                shared_ciphertext=list(prefix),minimum_identical_head_words=bound,whole_word_extension=depth>=3))
    return result

def main():
    assert not(HERE/'result.json').exists();start=time.perf_counter();reports=[]
    for n in [7,9,11,13]:
        k=n//2;roots=[list(range(n)),random.Random(889000+n).sample(range(n),n)]
        sizes=range(3,k+1)if n<13 else[6]
        for delta in [k,k+1]:
            for s in range(n):
                d=(delta-s)%n
                for root in roots:
                    for size in sizes:
                        for first in itertools.combinations(range(k),size):
                            record=explore(n,d,s,k,root,first)
                            reports.append(dict(n=n,d=d,s=s,k=k,key=root,first=first,**record))
                            assert time.perf_counter()-start<180
        print('FINITE',n,'cases',sum(sum(r['depth_counts'])for r in reports if r['n']==n),flush=True)
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    raw=json.loads(corpus.read_bytes());rows=[raw['full'][name]for name in raw['names']];assert sum(map(len,rows))==1036
    extracted=groups(rows,raw['names']);save('actual_groups.json',extracted)
    save('result.json',dict(status='PASS',cases=reports,total_prefix_cases=sum(sum(r['depth_counts'])for r in reports),
        repeat_cases=sum(r['repeated_label_cases']for r in reports),actual_groups=len(extracted),
        actual_new_whole_word_groups=sum(r['whole_word_extension']for r in extracted),seconds=time.perf_counter()-start,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in[HERE/'PLAN.md',HERE/'run.py',HERE/'actual_groups.json',corpus]}))
if __name__=='__main__':main()
