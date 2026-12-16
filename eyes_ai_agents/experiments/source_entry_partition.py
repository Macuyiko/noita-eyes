"""Minimum number of body entry states required by a within-field source prefix tree."""
import csv
from functools import lru_cache
import hashlib
import io
import itertools
import json
from pathlib import Path
import random
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(Path(__file__).with_name('book_passage_prefix')))
from run import normalize

def solve(rows,fields):
    names=list(rows)
    words=list(rows.values())
    lengths=list(map(len,words));n=len(names)
    pairs=list(itertools.combinations(range(n),2))
    def lcp(a,b):
        return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
    forks={p:lcp(words[p[0]],words[p[1]]) for p in pairs}
    # Each source trie node stores one representative start with maximal remaining space.
    depth=min(max(lengths),max(forks.values())+1)
    children=[{}];avail=[0];where=[None]
    for f,txt in fields.items():
        for s in range(len(txt)-min(lengths)+1):
            node=0;remain=len(txt)-s
            for d in range(min(depth,remain)+1):
                if remain>avail[node]:
                    avail[node]=remain;where[node]=(f,s)
                if d==min(depth,remain):break
                ch=txt[s+d]
                if ch not in children[node]:
                    children[node][ch]=len(children);children.append({});avail.append(0);where.append(None)
                node=children[node][ch]
    members=[tuple(i for i in range(n) if m>>i&1) for m in range(1<<n)]
    @lru_cache(None)
    def feasible(m,node,d):
        group=members[m]
        if avail[node]<max(lengths[i] for i in group):return None
        if len(group)==1:return ((group[0],*where[node]),)
        buckets={}
        for i in group:
            assert d<len(words[i])
            ch=words[i][d];buckets[ch]=buckets.get(ch,0)|(1<<i)
        if len(buckets)>len(children[node]):return None
        choices=[]
        for g in buckets.values():
            opts=[]
            for dest in children[node].values():
                res=feasible(g,dest,d+1)
                if res is not None:opts.append((dest,res))
            if not opts:return None
            choices.append(opts)
        choices.sort(key=len)
        def select(j,used):
            if j==len(choices):return ()
            for dest,res in choices[j]:
                if dest not in used:
                    tail=select(j+1,used|{dest})
                    if tail is not None:return res+tail
            return None
        return select(0,set())
    fits={m:v for m in range(1,1<<n) if (v:=feasible(m,0,0)) is not None}
    @lru_cache(None)
    def partitions(m):
        if not m:return [()]
        least=m&-m;out=[]
        for g in fits:
            if g&least and g&m==g:
                out.extend((g,)+tail for tail in partitions(g^m))
        if not out:return []
        best=min(map(len,out))
        return [p for p in out if len(p)==best]
    opt=partitions((1<<n)-1);assert opt
    witness=[fits[g] for g in opt[0]]
    for grp in witness:
        for (i,f,s),(j,h,t) in itertools.combinations(grp,2):
            assert lcp(fields[f][s:s+lengths[i]],fields[h][t:t+lengths[j]])==forks[tuple(sorted((i,j)))]
    return dict(minimum=len(opt[0]),optima=len(opt),allowed_groups=len(fits),witness=witness,
                obligatory_separations=[(names[i],names[j]) for i,j in pairs if ((1<<i)|(1<<j)) not in fits],
                partitions=opt,starts=sum(max(0,len(v)-min(lengths)+1) for v in fields.values()))

def main():
    source=ROOT/'data/corpus.json';data=json.loads(source.read_text())
    rows={n:v[1:] for n,v in data['full'].items()}
    book=ROOT/'experiments/book_source/resources/common.csv'
    reader=csv.reader(io.StringIO(book.read_bytes().decode('utf-8-sig'),newline=''))
    col=next(reader).index('en')
    fields={r[0]:r[col] for r in reader if r and ('book' in r[0].lower() or 'tablet' in r[0].lower())}
    assert len(fields)==63
    rng=random.Random(1923)
    results={}
    for mode in ('letters','space','printable'):
        pool={k:normalize(v,mode) for k,v in fields.items()}
        cases=[pool,{f:v[::-1] for f,v in pool.items()}]
        ctrl={}
        for f,v in pool.items():
            blocks=[v[i:i+16] for i in range(0,len(v),16)]
            rng.shuffle(blocks);ctrl[f]=''.join(blocks)
        cases.append(ctrl)
        results[mode]=[solve(rows,p) for p in cases]
        print(mode,[(q['minimum'],q['optima'],len(q['obligatory_separations'])) for q in results[mode]],flush=True)
    # Three disjoint body alphabets; header i selects one of three bank swaps.
    # After the header body heads use the identity move. Freeze templates and
    # encrypt the generated source strings using physical 83-card decks.
    plants=[]
    for rep in range(3):
        data_rows={};pages={};seeds=[]
        root=rng.sample(range(83),83)
        ctx=[rng.randrange(20) for _ in range(24)]
        for i,(name,actual) in enumerate(rows.items()):
            g=i%3;deck=root[:]
            for j in range(20):
                deck[j],deck[g*20+j]=deck[g*20+j],deck[j]
            word=ctx+[i]+[rng.randrange(20) for _ in range(len(actual)-25)]
            heads=[g*20+x for x in word]
            pages[name]=''.join(chr(256+x) for x in heads)
            data_rows[name]=[deck[h] for h in heads]
        chk=solve(data_rows,pages)
        # Within each class three held source fields share a 24-prefix. An
        # entry state cannot fit all nine because there are only three forks per prefix.
        assert chk['minimum']==3,chk['minimum']
        plants.append(dict(minimum=chk['minimum'],key=hashlib.sha256(bytes(root+[i%3 for i in range(9)])).hexdigest()))
    path=Path(__file__)
    path.with_suffix('.json').write_text(json.dumps(dict(results=results,plants=plants,order=data['names'],coordinates='CT raw0 encrypted header, raw[1,end) bodies. Each group shares one entry but groups freely independent. Source within one normalized field at arbitrary zero-based start, full body must fit. All target exposed.',hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in (path,source,book,path.with_name('book_passage_prefix')/'run.py')})))
if __name__=='__main__':main()
