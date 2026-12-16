from pathlib import Path
import sys,json,hashlib,random,time
from collections import Counter
from itertools import product,combinations
from pysat.solvers import Solver
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sys.path[:0]=[str(ROOT/'experiments/r3_global_tracks'),str(ROOT)]
from track import bits,chart,plant,verify,load_corpus,ALL,N

class Schedule:
    def __init__(self,rows,k,s,G):
        self.rows=rows
        self.k=k
        self.pre=((tuple((i+s)%N for i in range(N))),G)
        self.post=tuple(tuple(x.index(i) for i in range(N)) for x in self.pre)
        self.heads=((1<<k)-2,1)
        self.maps=[{p:1<<image[p] for p in range(N)} for image in self.pre]
        self.s=s
        self.G=G
        self.kids,self.parent,self.emit=chart(rows)
        self.paths=[]
        for row in rows:
            node=0;p=[]
            for c in row:
                node=self.kids[node][c];p.append(node)
            self.paths.append(p)
    def literal(self,row,word):
        slots=list(range(N));out=[]
        for z in word:
            strip=slots[:1] if z else slots[1:self.k]
            out.append(sum(1<<p for p in strip))
            slots=[slots[p] for p in self.pre[z]]
        return out
    def matching(self,domains):
        deck=[-1]*N
        for c in sorted(range(len(domains)),key=lambda x:domains[x].bit_count()):
            seen=0;witness=set()
            def place(a):
                nonlocal seen
                witness.add(a)
                options=domains[a]
                for p in bits(options):
                    q=1<<p
                    if seen&q:continue
                    seen|=q
                    if deck[p]<0 or place(deck[p]):
                        deck[p]=a;return True
                return False
            if not place(c):return None,witness
        return deck,None
    def local(self,length=7):
        cache={}
        for row,path in zip(self.rows,self.paths):
            for t in range(len(row)-length+1):
                names={}
                shape=tuple(names.setdefault(c,len(names)) for c in row[t:t+length])
                if shape not in cache:
                    banned=[]
                    for z in product((0,1),repeat=length):
                        origins=self.literal(shape,z);d=[ALL]*len(names)
                        for c,m in zip(shape,origins):d[c]&=m
                        if not all(d) or self.matching(d)[0] is None:banned.append(z)
                    cache[shape]=banned
                for z in cache[shape]:
                    yield tuple(-p if b else p for p,b in zip(path[t:t+length],z))
        for row in self.kids:
            for a,b in combinations(row.values(),2):yield (-a,-b)

    def negated(self,path,word,start,end):
        return tuple(-p if z else p for p,z in zip(path[start:end],word[start:end]))

    def falls(self,seq,assumed):
        if assumed[-1] < 0: d=self.heads[0]|self.heads[1]
        else:d=self.heads[assumed[-1]]
        for i in range(len(assumed)-2,-1,-1):
            mask=0
            for z in (0,1) if assumed[i]<0 else (assumed[i],):
                v=sum(self.maps[z][p] for p in bits(d))
                if i==0:v&=self.heads[z]
                elif z and seq[i]!=seq[0]:v&=~1
                mask|=v
            d=mask
            if not d:return True
        return not d

    def compact(self,seq,path,word):
        kept=word[:]
        for t in range(len(word)):
            kept[t]=-1
            if not self.falls(seq,kept):kept[t]=word[t]
        return tuple(-p if v else p for p,v in zip(path,kept) if v>=0)

    def clauses(self,z,tight=False):
        fail=set();positions=[ALL]*N
        evidence=[[] for _ in range(N)]
        for row,path in zip(self.rows,self.paths):
            word=[int(n in z) for n in path]
            trace=self.literal(row,word)
            old={}
            for t,(c,m) in enumerate(zip(row,trace)):
                if c in old:
                    a=old[c]
                    if not (m&trace[a]):
                        if tight and t-a<=25:
                            fail.add(self.compact(row[a:t+1],path[a:t+1],word[a:t+1]))
                        else:fail.add(self.negated(path,word,a,t+1))
                old[c]=t;positions[c]&=m
                evidence[c].append((path,word,t,m))
        if fail:
            return None,sorted(fail,key=lambda x:(len(x),x))[:96]
        if tight:
            for group in evidence:
                for (a,x,t,m),(b,y,u,n) in combinations(group,2):
                    if m&n or a is b:continue
                    common=0
                    while common<=min(t,u) and a[common]==b[common]:common+=1
                    clue=self.negated(a,x,common,t+1)+self.negated(b,y,common,u+1)
                    if clue:fail.add(clue)
            if fail:return None,sorted(fail,key=lambda x:(len(x),x))[:96]
        deck,missing=self.matching(positions)
        if deck:return deck,[]
        # Every demand for each Hall-deficient card was derived under its
        # fixed prefix. Retain just those schedules in the blocking clause.
        union=set()
        for c in missing:
            demands=evidence[c][:]
            if tight:
                for item in evidence[c]:
                    if item not in demands:continue
                    trial=ALL
                    for v in demands:
                        if v is not item:trial&=v[3]
                    if trial==positions[c]:demands.remove(item)
            for path,word,t,mask in demands:
                union.update(self.negated(path,word,0,t+1))
        return None,[tuple(sorted(union,key=abs))]
def run(family,kind,clip,cap,tight=False,stride=37,k=37,oracle=0):
    raw=[r[1:] for r in load_corpus().values()]
    i,s,w,*G=next(list(map(int,l.split())) for l in (ROOT/'experiments/r3_local_schedule/eyes.jobs').read_text().splitlines() if tuple(map(int,l.split()[:2]))==(family,stride))
    assert w>=k
    true=None
    if kind=='plant':
        key,words,raw=plant(raw,k,s,G,106500+i)
        if k<37:
            words=[[0 if h==0 else 1+(h-1)%(k-1) for h in row] for row in words]
            raw=[]
            for w in words:
                deck=key[:];out=[]
                for h in w:
                    out.append(deck[h]);deck=[deck[p] for p in G] if h==0 else deck[s:]+deck[:s]
                raw.append(out)
        true=key,words
    rows=[r[:clip] for r in raw]
    E=Schedule(rows,k,s,G)
    clauses=set(E.local())
    if kind=='eyes':
        path=ROOT/'experiments/r3_local_schedule/fused2.out'
        row=next(l.split() for l in path.read_text().splitlines() if tuple(map(int,l.split()[:3]))==(family,stride,k))
        assert row[3]=='1'
        for path,flags in zip(E.paths,row[7:],strict=True):
            for edge,m in zip(path,flags):
                if m in ('1','2'):clauses.add((edge if m=='2' else -edge,))

    meta=dict(family=i,stride=s,width=k,clip=clip,steps=len(E.emit)-1,initial_clauses=len(clauses),kind=kind,cap=cap)
    solutions=0;found=None
    if true:
        physical_key,words=true
        signed={p if h==0 else -p for path,row in zip(E.paths,words) for p,h in zip(path,row)}
        assert all(any(q in signed for q in c) for c in clauses)
        c,_=E.clauses({a for a in signed if a>0});assert c is not None
        meta['plant_key_hash']=hashlib.sha256(bytes(physical_key)).hexdigest()
        if oracle:clauses.update((v,) for path,row in zip(E.paths,words) for p,v in zip(path[:oracle],[q if h==0 else -q for q,h in zip(path,row)]))
    counters=Counter()
    started=time.monotonic()
    with Solver(name='cadical195',bootstrap_with=clauses) as solver:
        for it in range(cap):
            solver.conf_budget(5000)
            sat=solver.solve_limited()
            if sat is not True:
                why='unsat' if sat is False else 'conflict_cap';break
            z={q for q in solver.get_model() if q>0}
            deck,cuts=E.clauses(z,tight)
            if deck is not None:
                found=deck;why='physical_key'
                decoded=verify(deck,rows,k,s,G);assert decoded is not None
                for path,w in zip(E.paths,decoded):assert all((h==0)==(p in z) for h,p in zip(w,path))
                break
            if true:assert all(any(q in signed for q in c) for c in cuts)
            add=set(cuts)-clauses;assert add
            for c in add:
                counters['short' if len(c)<=24 else 'long']+=1
            clauses.update(add);solver.append_formula(add)
        else:why='schedule_cap'
    meta.update(status=why,iterations=it+1,new_clauses=dict(counters),seconds=round(time.monotonic()-started,3))
    if found:
        meta['deck']=found
        lengths=[]
        for row in raw:
            d=found[:];length=0
            for symbol in row:
                h=d.index(symbol)
                if h>=k:break
                length+=1;d=[d[p] for p in E.pre[h==0]]
            lengths.append(length)
        meta['replay']=lengths
    if true:meta['true_key']=true[0]
    (HERE/f'{kind}{i}_{clip}{"_tight" if tight else ""}_{s}_{k}_{oracle}.json').write_text(json.dumps(meta,indent=2))
    print(kind,i,why,meta['iterations'],meta['new_clauses'],meta.get('replay'),flush=True)

if __name__=='__main__':run(int(sys.argv[1]),sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),len(sys.argv)>5,*(map(int,sys.argv[6:])))






