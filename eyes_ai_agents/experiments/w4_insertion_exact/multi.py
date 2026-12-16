from collections import Counter
from pathlib import Path
from itertools import combinations
import hashlib,json,random,sys,time
from pysat.solvers import Solver
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from eyes import load_corpus
from experiments.right_update_trigger_screen.run import gen_prose

N=83
ALL=(1<<N)-1

def bits(x):
    while x:
        b=x&-x;x^=b
        yield b.bit_length()-1

def chart(rows):
    kids=[{}];parent=[-1];edge=[-1]
    for row in rows:
        n=0
        for c in row:
            if c not in kids[n]:
                kids[n][c]=len(kids);kids.append({});parent.append(n);edge.append(c)
            n=kids[n][c]
    return kids,parent,edge

def permute(mask,images):
    return sum(1<<images[p] for p in bits(mask))

def plant(rows,k,s,G,seed):
    rng=random.Random(seed)
    words=[gen_prose(rng,len(r)) for r in rows]
    shared=words[0][:24]
    words[1][:24]=words[2][:24]=shared
    key=rng.sample(range(N),N);ct=[]
    for word in words:
        p=key[:];r=[]
        for h in word:
            r.append(p[h]);p=[p[v] for v in G] if h==0 else p[s:]+p[:s]
        ct.append(r)
    return key,words,ct

class Encoder:
    def __init__(self,rows,k,s,G,known=None):
        self.k=k
        self.kids,self.parent,self.edge=chart(rows)
        self.n=len(self.kids)
        self.z=list(range(self.n));self.vars=self.n-1;self.clauses=[]
        self.read=(1<<k)-1
        self.pre=[[(p+s)%N for p in range(N)],G]
        self.post=[[r.index(x) for x in range(N)] for r in self.pre]
        self.root={}
        self.states={}
        self.snapshot=None
        self.guide={}
        self.model=[]
        if known is not None:
            key,words=known
            self.guide[0]=key
            for r,w in zip(rows,words):
                t=0;deck=key
                for c,h in zip(r,w):
                    assert deck[h]==c
                    t=self.kids[t][c]
                    self.model.append(t if h==0 else -t)
                    deck=[deck[p] for p in self.pre[h==0]]
                    assert self.guide.setdefault(t,deck)==deck
        for outgoing in self.kids:
            for a,b in combinations(outgoing.values(),2):
                self.add(-a,-b)

    def add(self,*cl):
        self.clauses.append(cl)

    def track(self,label):
        domain=[ALL]*self.n
        for n in range(self.n-1,-1,-1):
            for c,v in self.kids[n].items():
                a,b=self.eligible(c,label)
                domain[n]&=(a&permute(domain[v],self.pre[0]))|(b&permute(domain[v],self.pre[1]))
        if not domain[0]:
            self.add();return
        for n in range(1,self.n):
            a,b=self.eligible(self.edge[n],label)
            p=domain[self.parent[n]]
            domain[n]&=permute(p&a,self.post[0])|permute(p&b,self.post[1])
        slot=[]
        for d in domain:
            ids={}
            for p in bits(d):
                self.vars+=1;ids[p]=self.vars
            slot.append(ids)
        self.add(*slot[0].values())
        for x,y in combinations(slot[0].values(),2):self.add(-x,-y)
        for d in self.root.values():
            for p,x in d.items():
                if p in slot[0]:self.add(-x,-slot[0][p])
        self.root[label]=slot[0]
        if self.snapshot is not None:self.states[label]={t:slot[t] for t in self.snapshot.get(label,())}
        for n in range(1,self.n):
            a,b=self.eligible(self.edge[n],label)
            for p,v in slot[self.parent[n]].items():
                for z,allowed in enumerate((a,b)):
                    literal=self.z[n] if z==0 else -self.z[n]
                    u=slot[n].get(self.post[z][p],0)
                    if u and allowed>>p&1:self.add(literal,-v,u)
                    else:self.add(literal,-v)
        if self.guide:
            for n,deck in self.guide.items():
                p=deck.index(label)
                assert p in slot[n]
                self.model.extend(v if q==p else -v for q,v in slot[n].items())

    def eligible(self,c,label):
        if c==label:
            return self.read^1,1
        return ALL,ALL^1

    def decode(self,model):
        chosen=set(x for x in model if x>0)
        if len(self.root)!=N:return None
        key=[-1]*N
        for label,slots in self.root.items():
            ps=[p for p,l in slots.items() if l in chosen]
            assert len(ps)==1 and key[ps[0]]<0
            key[ps[0]]=label
        return key

def verify(key,rows,k,s,G):
    words=[]
    for r in rows:
        d=key[:];word=[]
        for c in r:
            h=d.index(c)
            if h>=k:return None
            word.append(h);d=[d[i] for i in G] if h==0 else d[s:]+d[:s]
        words.append(word)
    return words

