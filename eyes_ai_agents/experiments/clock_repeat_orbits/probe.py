from collections import defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
import json
from math import gcd
from pathlib import Path
from random import Random

HERE=Path(__file__).resolve().parent
WINDOWS={'H1':('E2',39,'E2',74,32),'H2':('E4',57,'E5',58,33),
         'H3':('E4',68,'W4',71,34),'H5':('W1',29,'E2',34,28)}


def observations(rows,n):
    seen=[set() for _ in range(n)]
    for row in rows:
        for t,label in enumerate(row):
            seen[label].add(t)
    return seen


def components(edges):
    vertex=defaultdict(list)
    for a,b,step in edges:
        vertex[a].append((b,step))
        vertex[b].append((a,-step))
    available=set(vertex)
    result=[]
    while available:
        root=min(available)
        pos={root:0}
        todo=[root]
        period=0
        while todo:
            a=todo.pop()
            available.discard(a)
            for b,step in vertex[a]:
                wanted=pos[a]+step
                if b in pos:
                    period=gcd(period,abs(pos[b]-wanted))
                else:
                    pos[b]=wanted
                    todo.append(b)
        result.append((tuple(sorted(pos.items())),period))
    return sorted(result,key=lambda c:(-len(c[0]),c[0]))


def rotate(mask,d,n):
    return ((mask<<d)|(mask>>(n-d)))&((1<<n)-1)


class Bounds:
    def __init__(self,seen,prior):
        self.seen=seen
        self.n=len(seen)
        self.lower=[0]
        for l in range(1,self.n+1):
            require=sorted(len({t%l for t in times}) for times in seen)[l-1]
            self.lower.append(max(require,prior.get(l,0)))
        self.remaining=[0]
        for l in range(1,self.n+1):
            self.remaining.append(min(self.lower[w]+self.remaining[l-w] for w in range(1,l+1)))
        self.component=lru_cache(maxsize=2500)(self.patterns)
        self.pair=lru_cache(maxsize=2500)(self.pair_lower)

    def patterns(self,component):
        coords,period=component
        offers=[]
        for l in range(len(coords),self.n+1):
            if period%l:
                continue
            positions={p%l for _,p in coords}
            if len(positions)!=len(coords):
                continue
            required={((p-t)%l) for c,p in coords for t in self.seen[c]}
            offers.append((l,sum(1<<r for r in positions),sum(1<<h for h in required)))
        return tuple(offers)

    def pair_lower(self,a,b):
        n=self.n
        first,second=self.component(a),self.component(b)
        same,different,cycle=n+1,n+1,n+1
        by_length={l:(p,h) for l,p,h in second}
        for l,p,h in first:
            if l not in by_length or len(a[0])+len(b[0])>l:
                continue
            q,g=by_length[l]
            local=min(((h|rotate(g,r,l)).bit_count() for r in range(l) if not p&rotate(q,r,l)),
                      default=n+1)
            if local<=n:
                same=min(same,max(self.lower[l],local)+self.remaining[n-l])
                if l==n:
                    cycle=max(self.lower[l],local)
        for l,_,h in first:
            ac=max(self.lower[l],h.bit_count())
            for m,_,g in second:
                if l+m<=n:
                    different=min(different,ac+max(self.lower[m],g.bit_count())+self.remaining[n-l-m])
        return min(same,different),cycle

    def calc(self,edges):
        linked=components(edges)
        n=self.n
        minima=[self.remaining[n],self.lower[n]]
        strongest=[None,None]
        component_sizes=[len(c[0]) for c in linked]
        for idx,part in enumerate(linked):
            offers=self.component(part)
            individual=min((max(self.lower[l],h.bit_count())+self.remaining[n-l] for l,_,h in offers),
                           default=n+1)
            one=min((max(self.lower[n],h.bit_count()) for l,_,h in offers if l==n),default=n+1)
            for col,value in enumerate((individual,one)):
                if value>minima[col]:
                    minima[col]=value
                    strongest[col]=[idx]
        for i,j in combinations(range(min(6,len(linked))),2):
            pair=self.pair(linked[i],linked[j])
            for col,value in enumerate(pair):
                if value>minima[col]:
                    minima[col]=value
                    strongest[col]=[i,j]
        pieces=[]
        for ids in strongest:
            description=[]
            for i in ids or []:
                part=linked[i]
                description.append(dict(coordinates=part[0],period=part[1],
                     supports={l:h.bit_count() for l,_,h in self.component(part)}))
            pieces.append(description)
        return dict(arbitrary=minima[0],cycle=minima[1],
                    components=component_sizes,drivers=pieces)


def physical_controls():
    rng=Random(1231002)
    count=0
    for n in (5,7,11,83):
        for replicate in range(20 if n<83 else 5):
            deck=rng.sample(range(n),n)
            lengths=[n] if replicate%2 else [n//2,n-n//2]
            cycles,head=[],[]
            start=0
            for l in lengths:
                cycles.append(deck[start:start+l])
                head.extend((len(cycles)-1,r) for r in rng.sample(range(l),max(1,l//2)))
                start+=l
            body=[rng.choice(head) for _ in range(51)]
            other=[rng.choice(head) for _ in range(4)]+body+[rng.choice(head) for _ in range(3)]
            rows=[[cycles[c][(t+r)%len(cycles[c])] for t,(c,r) in enumerate(word)]
                  for word in [body,other]]
            seen=observations(rows,n)
            graph=[(c,r,4) for c,r in zip(rows[0],rows[1][4:])]
            result=Bounds(seen,{}).calc(graph)
            assert result['arbitrary']<=len(head)
            if len(lengths)==1:
                assert result['cycle']<=len(head)
            count+=1
    return count


def main():
    source=(HERE.parent.parent/'data'/'corpus.json').read_bytes()
    full=json.loads(source)['full']
    assert sum(map(len,full.values()))==1036 and len(full)==9
    history=(HERE.parent/'clock_short_orbits'/'result.json').read_bytes()
    one=(HERE.parent/'clock_head_cover'/'audit.json').read_bytes()
    shorter=json.loads(history)
    assert shorter['corpus_sha256']==sha256(source).hexdigest()
    output=dict(corpus_sha256=sha256(source).hexdigest(),small_orbit_sha256=sha256(history).hexdigest(),
                single_cycle_sha256=sha256(one).hexdigest(),code_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                physical=physical_controls(),windows=WINDOWS,trials=[])
    for offset in (0,1):
        seen=observations([row[offset:] for row in full.values()],83)
        prior={r['length']:r['lower'] for r in shorter['trials'] if r['offset']==offset}
        assert list(sorted(prior))==list(range(1,23))
        prior[83]=json.loads(one)['head_bounds'][str(offset)]['lower']
        machine=Bounds(seen,prior)
        for name,(a,i,b,j,length) in WINDOWS.items():
            trace=list(zip(full[a][i:i+length],full[b][j:j+length]))
            assert len(trace)==length and j>i
            cases=[]
            for dropped in range(3):
                minima=[84,84]
                examples=[None,None]
                checked=0
                for drop in combinations(range(length),dropped):
                    edges=[(s,t,j-i) for k,(s,t) in enumerate(trace) if k not in drop]
                    r=machine.calc(edges)
                    checked+=1
                    for col,field in enumerate(('arbitrary','cycle')):
                        if r[field]<minima[col] or examples[col] is None:
                            minima[col]=r[field]
                            examples[col]=dict(drop=drop,result=r)
                cases.append(dict(dropped=dropped,checked=checked,minima=minima,examples=examples))
            print(offset,name,{r['dropped']:r['minima'] for r in cases},flush=True)
            output['trials'].append(dict(offset=offset,window=name,cases=cases))
    (HERE/'result.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
