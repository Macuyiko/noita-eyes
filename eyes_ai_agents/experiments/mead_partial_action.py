"""Fold observed inverse shuffle paths, then extend the partial bijections."""
import hashlib
import json
import random
from pathlib import Path

here = Path(__file__).resolve().parent
source = here / "mead_class_screen.md"
corpus = here.parent / "data/corpus.json"
text = source.read_text().split("Plaintext candidate: ")[1].splitlines()[0]
row = json.loads(corpus.read_bytes())["full"]["E4"][1:119]
letters = sorted(set(text))

class Graph:
    def __init__(self):
        self.par=[]
        self.edges=[]
        self.tags=[]
        self.head=[self.node((i,-1)) for i in range(len(letters))]
        self.root=[self.node((-1,i)) for i in range(83)]

    def node(self, tags=(-1,-1)):
        i=len(self.par)
        self.par.append(i)
        self.edges.append([-1]*4)
        self.tags.append(tags)
        return i

    def find(self,i):
        while i!=self.par[i]:
            self.par[i]=self.par[self.par[i]]
            i=self.par[i]
        return i

    def join(self,a,b):
        todo=[(a,b)]
        while todo:
            a,b=map(self.find,todo.pop())
            if a==b:continue
            x,y=self.tags[a],self.tags[b]
            if any(u>=0 and v>=0 and u!=v for u,v in zip(x,y)):return False
            self.tags[a]=tuple(map(max,zip(x,y)))
            self.par[b]=a
            for k,v in enumerate(self.edges[b]):
                if v<0:continue
                u=self.edges[a][k]
                if u>=0:todo.append((u,v))
                else:self.edges[a][k]=v
        return True

    def path(self,start,steps,end):
        a=self.find(start)
        for k in steps:
            v=self.edges[a][k]
            if v<0:
                v=self.node()
                self.edges[a][k]=v
                self.edges[v][k^1]=a
            a=self.find(v)
        return self.join(a,end)

    def compact(self):
        live=[i for i in range(len(self.par)) if i==self.find(i)]
        indices={i:j for j,i in enumerate(live)}
        def ix(i):return indices[self.find(i)]
        g=Graph.__new__(Graph)
        g.par=list(range(len(live)))
        g.tags=[self.tags[i] for i in live]
        g.edges=[[ix(v) if v>=0 else -1 for v in self.edges[i]] for i in live]
        g.head=list(map(ix,self.head))
        g.root=list(map(ix,self.root))
        return g

def build(txt,ct,group):
    g=Graph()
    steps=[]
    for ch,c in zip(txt,ct):
        if not g.path(g.head[letters.index(ch)],reversed(steps),g.root[c]):return None
        steps.append(2*int(ch in group)+1)
    return g.compact()

def witness(g,txt,ct,group):
    n=len(g.par)
    moves=[]
    for k in (0,2):
        p=[r[k] for r in g.edges]
        missing=iter(sorted(set(range(n))-set(p)))
        p=[next(missing) if x<0 else x for x in p]
        assert sorted(p)==list(range(n))
        moves.append(p)
    deck=[-1]*n
    for c,i in enumerate(g.root):deck[i]=c
    dummy=iter(range(83,n))
    deck=[next(dummy) if x<0 else x for x in deck]
    key=dict(deck=deck.copy(),heads=g.head,rows=moves)
    for ch,c in zip(txt,ct):
        assert deck[g.head[letters.index(ch)]]==c
        moved=[-1]*n
        for i,j in enumerate(moves[int(ch in group)]):moved[j]=deck[i]
        deck=moved
    return key

def pack(g,seed):
    # Disjoint incident edge types allow identification without inducing folds.
    # A pass never splits a previously identified position.
    rng=random.Random(seed)
    while True:
        order=list(range(len(g.par)))
        rng.shuffle(order)
        buckets={}
        merged=0
        for u in order:
            mask=sum(1<<j for j,x in enumerate(g.edges[u]) if x>=0)
            mask|=sum(16<<j for j,x in enumerate(g.tags[u]) if x>=0)
            for other,items in buckets.items():
                if items and not (other & mask):
                    v=items.pop()
                    assert g.join(u,v)
                    merged+=1
                    mask|=other
                    break
            buckets.setdefault(mask,[]).append(u)
        g=g.compact()
        if not merged:return g

def run(txt,ct,group):
    g=build(txt,ct,group)
    if g is None:return None
    best=min((pack(g.compact(),s) for s in range(4)),key=lambda h:len(h.par))
    return dict(folded=len(g.par),slots=len(best.par),key=witness(best,txt,ct,group))

def alternatives(txt,ct,group):
    ok=[]
    for c in range(83):
        trial=ct[:-1]+[c]
        g=build(txt,trial,group)
        if g is not None:
            witness(g,txt,trial,group)
            ok.append(c)
    return ok

def plant():
    rng=random.Random(1703)
    deck=list(range(83))
    rng.shuffle(deck)
    moves=[rng.sample(range(83),83) for _ in range(2)]
    out=[]
    for ch in text:
        out.append(deck[letters.index(ch)])
        p=moves[int(ch in "an")]
        deck=[deck[i] for i in sorted(range(83),key=p.__getitem__)]
    return out

out={}
for group in ("an","en"):
    out[group]=run(text,row,group)
    assert out[group]
    out[group]["last_domain"]=alternatives(text,row,group)
    assert row[-1] in out[group]["last_domain"]
out["plant"]=run(text,plant(),"an")
assert out["plant"]
out["rotated"]={s:run(text[17:]+text[:17],row,s) for s in ("an","en")}
assert build("ee",[1,2],"an") is not None
assert build("eee",[1,1,2],"an") is None
out["scope"]="E4 raw[1,119); exact exposed Mead crib. Arbitrarily large deck allowed, first 83 initial labels pairwise distinct; extra labels never emitted in replay. Slots upper bounds. Last-cell alternatives exhaust this unbounded-card model. Seeded plant and rotate17 at fixed groupings."
out["hashes"]={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,corpus,Path(__file__))}
Path(__file__).with_suffix(".json").write_text(json.dumps(out))
print([(s,out[s]["folded"],out[s]["slots"],len(out[s].get("last_domain",[]))) for s in ("an","en","plant")])
