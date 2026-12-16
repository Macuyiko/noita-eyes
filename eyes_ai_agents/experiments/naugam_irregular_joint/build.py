from pathlib import Path
import sys,json,random,hashlib,itertools
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1];PREV=HERE.parent/'naugam_irregular_pairs'
sys.path.insert(0,str(PREV))
from experiment import shapes,source,sha
def masks():
    geom=dict(shapes())
    return [tuple(sorted((p-q)%83 for p in range(83) if geom[tuple(sig)]>>p&1)) for sig,q in json.loads((PREV/'opening.json').read_text())['singleton']]
def plant(ms,lengths):
    rng=random.Random(101900);key=rng.sample(range(83),83)
    for p,c in [(75,66),(25,5)]:
        j=key.index(c);key[p],key[j]=key[j],key[p]
    chosen=ms[0];starts=rng.sample(sorted(set(chosen)-{75,42,25}),9)
    words=[];rows=[]
    for n,h in zip(lengths,starts):
        deck=key.copy();word=[h,0,8]+rng.choices(chosen,k=n-3);row=[]
        for h in word:
            row.append(deck[h]);j=(h+33)%83;deck[h],deck[j]=deck[j],deck[h];deck=deck[-8:]+deck[:-8]
        assert row[1:3]==[66,5]
        words.append(word);rows.append(row)
    return key,words,rows
class Formula:
    def __init__(self,f,validate):
        self.f=f;self.n=0;self.m=0;self.assignment=bytearray(1) if validate else None
    def var(self,value=False):
        self.n+=1
        if self.assignment is not None:self.assignment.append(bool(value))
        return self.n
    def add(self,*lits):
        if self.assignment is not None:
            assert any(bool(self.assignment[abs(v)])==(v>0) for v in lits)
        self.f.write(' '.join(map(str,lits))+' 0\n');self.m+=1
    def bits(self,value):
        return [self.var(value>>i&1) for i in range(7)]
    def unique(self,xs):
        self.add(*xs)
        # Prefix flags suffice for an at-most-one encoding.
        prev=None;prefix=False
        for x in xs[:-1]:
            if self.assignment is not None:prefix|=bool(self.assignment[x])
            v=self.var(prefix);self.add(-x,v)
            if prev:
                self.add(-prev,v);self.add(-x,-prev)
            prev=v
        if prev:self.add(-xs[-1],-prev)
def equal(code,bits):
    return [v if code>>i&1 else -v for i,v in enumerate(bits)]
def build(tag,rows,ms,truth=None):
    root=truth[0] if truth else [0]*83
    words=truth[1] if truth else None
    data=HERE/(tag+'.cnf')
    with data.open('w+',encoding='ascii',newline='\n') as f:
        f.write(' '*79+'\n');b=Formula(f,truth is not None)
        rootvars=[b.bits(c) for c in root]
        for bits in rootvars:
            for c in range(83,128):b.add(*[-v for v in equal(c,bits)])
        for p,j in itertools.combinations(range(83),2):
            diff=[]
            for k,(a,v) in enumerate(zip(rootvars[p],rootvars[j])):
                x=b.var(((root[p]^root[j])>>k)&1)
                b.add(-x,a,v);b.add(-x,-a,-v);diff.append(x)
            b.add(*diff)
        for p,c in [(75,66),(25,5)]:
            for v in equal(c,rootvars[p]):b.add(v)
        sels=[b.var(i==0) for i in range(len(ms))];b.unique(sels)
        heads=sorted(set.union(*map(set,ms)))
        enabled={}
        for p in heads:
            v=enabled[p]=b.var(p in ms[0])
            for s,m in zip(sels,ms):b.add(-s,v if p in m else -v)
        for i,row in enumerate(rows):
            state=rootvars;deck=root.copy()
            for t,c in enumerate(row):
                hset=[0] if t==1 else [8] if t==2 else heads
                htrue=words[i][t] if truth else -1
                pick={p:b.var(p==htrue) for p in hset}
                b.unique(list(pick.values()))
                for p,s in pick.items():
                    b.add(-s,enabled[p])
                    for v in equal(c,state[p]):b.add(-s,v)
                    b.add(s,*[-v for v in equal(c,state[p])])
                for p in range(83):
                    if p not in pick:b.add(*[-v for v in equal(c,state[p])])
                if t==len(row)-1:break
                if truth:
                    j=(htrue+33)%83
                    deck[htrue],deck[j]=deck[j],deck[htrue]
                child=[None]*83
                for p,bits in enumerate(state):
                    active=pick.get(p);passive=pick.get((p-33)%83)
                    if not(active or passive):child[(p+8)%83]=bits;continue
                    after=child[(p+8)%83]=b.bits(deck[p])
                    guard=tuple(s for s in [active,passive] if s)
                    for k,(v,y) in enumerate(zip(bits,after)):
                        b.add(*guard,-v,y);b.add(*guard,v,-y)
                        if active:
                            w=state[(p+33)%83][k]
                            b.add(-active,-w,y);b.add(-active,w,-y)
                        if passive:b.add(-passive,y if c>>k&1 else -y)
                    if passive:b.add(passive,*[-v for v in equal(c,after)])
                state=child
                if truth:deck=deck[-8:]+deck[:-8]
        header=f'p cnf {b.n} {b.m}';assert len(header)<79;f.seek(0);f.write(header.ljust(79))
    return dict(variables=b.n,clauses=b.m,cnf_sha256=sha(data),input_sha256=hashlib.sha256(bytes(sum(rows,[]))).hexdigest())
if __name__=='__main__':
    ms=masks();assert len(set(ms))==62
    rows=source()[0][1];key,words,plantrows=plant(ms,list(map(len,rows)))
    control=build('control',plantrows,ms,(key,words))
    actual=build('actual',rows,ms)
    result=dict(control=control,actual=actual,corpus_sha256=sha(ROOT/'data/corpus.json'),key_sha256=hashlib.sha256(bytes(key)).hexdigest(),words_sha256=hashlib.sha256(bytes(sum(words,[]))).hexdigest(),masks=ms)
    (HERE/'inputs.json').write_text(json.dumps(result,separators=(',',':')))
