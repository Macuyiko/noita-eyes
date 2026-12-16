"""Track two actual card positions under one fixed emit/swap/rotate key."""
import hashlib
import itertools
import json
import random
from collections import Counter, defaultdict
from pathlib import Path
from four_copy_no_doubles import ROOT, N


class PairTracker:
    def __init__(self,key):
        self.heads=set(key['heads'].values())
        self.moves={int(h):v for h,v in key['moves'].items()}
        self.full=sum(1<<(N*i+j) for i in range(N) for j in range(N) if i!=j)
        # Rotation can wrap either coordinate; its four masks are disjoint.
        self.rotate=defaultdict(int)
        tables=[defaultdict(int) for _ in range(3)]
        for i,j in itertools.permutations(range(N),2):
            bit=1<<(N*i+j)
            self.rotate[N*((i-1)%N)+(j-1)%N-(N*i+j)]|=bit
            possible=[set() for _ in tables]
            for h in self.heads:
                a,b=self.moves.get(h,(-1,-1))
                u=b if i==a else a if i==b else i
                v=b if j==a else a if j==b else j
                event=1 if i==h else 2 if j==h else 0
                possible[event].add(N*(u-i)+v-j)
            for table,changes in zip(tables,possible):
                for delta in changes:table[delta]|=bit
        self.tables=tables

    @staticmethod
    def apply(states,table):
        out=0
        for d,mask in table.items():
            value=states&mask
            out|=value<<d if d>=0 else value>>-d
        return out

    def step(self,states,event):
        return self.apply(self.apply(states,self.tables[event]),self.rotate)

    def alive(self,row,a,b):
        states=self.full
        for t,c in enumerate(row):
            states=self.step(states,1 if c==a else 2 if c==b else 0)
            if not states:return False,t
        return True,len(row)


def scan(rows,tracker):
    result={}
    for n,r in rows.items():
        four={r[i] for i in range(len(r)-4) if r[i]==r[i+4]}
        counts=Counter(r)
        failures=[]
        total=0
        for a,b in itertools.combinations(sorted(c for c in counts if counts[c]>=2),2):
            if a not in four and b not in four:continue
            total+=1
            ok,t=tracker.alive(r,a,b)
            if not ok:
                # Latest possible start ending by the first failing prefix.
                lo=0;hi=t+1
                while lo+1<hi:
                    mid=(lo+hi)//2
                    if tracker.alive(r[mid:t+1],a,b)[0]:hi=mid
                    else:lo=mid
                failures.append([a,b,lo,t+1])
        result[n]=dict(pairs=total,failures=failures,lag4=sum(x==y for x,y in zip(r,r[4:])))
    return result


def generate(lengths,key,seed):
    rng=random.Random(seed)
    heads=sorted(set(key['heads'].values()))
    moves={int(h):v for h,v in key['moves'].items()}
    rows={}
    for n,length in lengths.items():
        deck=rng.sample(range(N),N);r=[]
        for _ in range(length):
            h=rng.choice(heads);r.append(deck[h])
            if h in moves:
                a,b=moves[h];deck[a],deck[b]=deck[b],deck[a]
            deck=deck[1:]+deck[:1]
        rows[n]=r
    return rows


if __name__=='__main__':
    source=ROOT/'data/corpus.json'
    prior=Path(__file__).with_name('four_copy_no_doubles.json')
    rows=json.loads(source.read_bytes())['full']
    model=json.loads(prior.read_bytes())['results'][0]
    tracker=PairTracker(model['key'])
    control=generate({n:len(r) for n,r in rows.items()},model['key'],37)
    cal=scan(control,tracker)
    assert all(not x['failures'] for x in cal.values())
    result=scan(rows,tracker)
    print({n:(v['lag4'],v['pairs'],len(v['failures'])) for n,v in result.items()})
    out=dict(result=result,control=cal,control_sha256=hashlib.sha256(json.dumps(control,sort_keys=True).encode()).hexdigest(),key_sha256=model['key_sha256'],coordinates='raw0 header-inclusive; half-open',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,prior,Path(__file__))})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))
