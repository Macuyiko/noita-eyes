"""Exact minimum number of freely assigned initial word states; compare deterministic bits."""
from collections import Counter,defaultdict
from hashlib import sha256
from pathlib import Path
import csv,itertools,json,random
from word_prefix_reset_fields import tokenize

def chunks(edges,start,ct):
    words=[]
    for i,c in enumerate(ct):
        prefix,letter=edges[start+i]
        if not prefix:words.append([])
        words[-1].append((letter,c))
    return words

def minimum(words):
    # At a trie node, each (PT,CT) child needs its own minimum number of
    # parent states. Distinct children sharing a PT or CT endpoint cannot
    # share states. A bipartite multigraph of these weighted edges can be
    # edge-colored with exactly its maximum degree (Konig's theorem).
    if len(words)<=1:return int(bool(words))
    buckets=defaultdict(list)
    for w in words:
        if w:buckets[w[0]].append(w[1:])
    left=Counter();right=Counter()
    for (a,b),suffixes in buckets.items():
        d=minimum(suffixes)
        left[a]+=d;right[b]+=d
    return max(1,max(left.values(),default=0),max(right.values(),default=0))

def compatible(group):
    forward={};reverse={}
    for w in group:
        prefix=''
        for a,b in w:
            if forward.get((prefix,a),b)!=b or reverse.get((prefix,b),a)!=a:return False
            forward[prefix,a]=b;reverse[prefix,b]=a;prefix+=a
    return True

def brute(words):
    groups=[]
    def visit(i,k):
        if i==len(words):return True
        for g in groups:
            g.append(words[i])
            if compatible(g) and visit(i+1,k):return True
            g.pop()
        if len(groups)<k:
            groups.append([words[i]])
            if visit(i+1,k):return True
            groups.pop()
        return False
    for k in range(1,len(words)+1):
        groups.clear()
        if visit(0,k):return k

def fixed(words,train,mode):
    f={};inverse={};bit=0;t=0;pred=0;prefix_ok=False
    for j,w in enumerate(words):
        prefix=''
        for a,b in w:
            if t==train:frozen=f.copy();prefix_ok=True
            edge=(bit,prefix,a); rev=(bit,prefix,b)
            if f.get(edge,b)!=b or inverse.get(rev,a)!=a:return prefix_ok,False,pred
            if t>=train and edge in frozen:pred+=1
            f[edge]=b;inverse[rev]=a;prefix+=a;t+=1
        length=sum(a!=' ' for a,_ in w)
        if mode=='alternate':bit^=1
        if mode=='previous_length':bit=length%2
    return True,True,pred

def control(words,mode,rng):
    maps={};avail=defaultdict(lambda:list(range(83)));out=[];bit=0
    for w in words:
        prefix='';chunk=[]
        for a,_ in w:
            edge=(bit,prefix,a)
            if edge not in maps:
                pool=avail[bit,prefix];maps[edge]=pool.pop(rng.randrange(len(pool)))
            chunk.append((a,maps[edge]));prefix+=a
        out.append(chunk)
        if mode=='alternate':bit^=1
        else:bit=sum(a!=' ' for a,_ in w)%2
    return out

if __name__=="__main__":
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',here/'book_source/resources/common.csv',here/'word_prefix_reset_fields.py',Path(__file__)]
    panels={n:w[1:] for n,w in json.loads(files[0].read_bytes())['full'].items()}
    rng=random.Random(2016)
    for _ in range(1500):
        ws=[[('abc'[rng.randrange(3)],rng.randrange(3)) for _ in range(rng.randint(1,4))] for _ in range(rng.randint(1,8))]
        assert minimum(ws)==brute(ws)
    with files[1].open(encoding='utf-8-sig',newline='') as f:
        reader=csv.reader(f);langs=next(reader)[1:12];fields=list(reader)
    out={}
    for visible in (True,False):
        hist=Counter();bylang={};predicted=[];plants=[];modes=('alternate','previous_length')
        for col,lang in enumerate(langs,1):
            totals=Counter()
            for field in fields:
                if len(field)<=col:continue
                edges,starts=tokenize(field[col],visible)
                if len(edges)<min(map(len,panels.values())):continue
                for n,row in panels.items():
                    for start in starts:
                        if start+len(row)>len(edges):break
                        ws=chunks(edges,start,row);k=minimum(ws);hist[k]+=1
                        if k<=2:totals['free_two']+=1
                        for mode in modes:
                            pre,full,pred=fixed(ws,len(row)*2//3,mode)
                            totals[mode+'_prefix']+=pre;totals[mode+'_full']+=full
                            if full and pred:predicted.append([lang,field[0],n,start,mode,pred])
                        if len(plants)<18 and len(ws)>12 and all(q[0]!=field[0] for q in plants):
                            mode=modes[len(plants)%2];pw=control(ws,mode,rng)
                            pre,full,pr=fixed(pw,len(row)*2//3,mode);assert full and minimum(pw)<=2
                            plants.append([field[0],mode,pr,minimum(pw)])
            bylang[lang]=dict(totals)
        out[str(visible)]=dict(histogram=dict(hist),by_language=bylang,predicted=predicted,plants=plants)
        print(visible,dict(hist),len(predicted),predicted[:3],flush=True)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=out,coords='Raw1 bodies, independently per word-initial placement and panel; previous-length bit begins at 0 and is overwritten by preceding nonspace-letter count modulo 2. Alternating bit starts 0 WLOG. Exact minimum over arbitrary word-wise state choices and arbitrary per-prefix injective maps; no shared transition requirement for minimum. Suffix last third, only predictions already fixed on training scored. Previously exposed.',hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))
