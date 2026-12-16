"""Known-text graph for commuting updates, with the space-only clock as a submodel."""
from collections import Counter,defaultdict
from hashlib import sha256
import json
from pathlib import Path
import random

HERE=Path(__file__).resolve().parent
PRIMES=[n for n in range(2,84) if all(n%p for p in range(2,int(n**.5)+1))]


def space_only(word,ct):
    marks=[(t,c) for t,(a,c) in enumerate(zip(word,ct)) if a==' ']
    if not marks:return True
    distinct=len({c for t,c in marks})
    for length in range(distinct,84):
        for extra in range(length):
            by_label={}
            by_residue={}
            for rank,(t,c) in enumerate(marks):
                pos=(t+extra*rank)%length
                if by_label.setdefault(c,pos)!=pos or by_residue.setdefault(pos,c)!=c:break
            else:
                r=0
                for t,(a,c) in enumerate(zip(word,ct)):
                    if a==' ':r+=1
                    elif by_label.get(c)==(t+extra*r)%length:break
                else:return True
    return False


def charts(word,ct,mode):
    chars={a:i for i,a in enumerate(sorted(set(word)))}
    dim=len(chars) if mode=='all' else 2
    count=[0]*dim
    edges=defaultdict(list)
    for a,c in zip(word,ct):
        # Head and label IDs are different kinds of nodes; they may occupy the
        # same physical position. Distinct nodes of the same kind cannot.
        head=83+chars[a]
        edges[head].append((c,tuple(count)))
        edges[c].append((head,tuple(-v for v in count)))
        count[chars[a] if mode=='all' else int(a==' ')]+=1
    visited={}
    components=[]
    for root in edges:
        if root in visited:continue
        queue=[root]
        visited[root]=(0,)*dim
        equations=set()
        for x in queue:
            for y,delta in edges[x]:
                potential=tuple(a+b for a,b in zip(visited[x],delta))
                if y not in visited:
                    visited[y]=potential
                    queue.append(y)
                elif potential!=visited[y]:
                    eq=tuple(a-b for a,b in zip(potential,visited[y]))
                    equations.add(eq if next(a for a in eq if a)>0 else tuple(-v for v in eq))
        components.append(([visited[x] for x in queue if x<83],[visited[x] for x in queue if x>=83],equations))
    return components


def clock_component(labels,heads,eqs):
    for length in range(max(len(labels),len(heads)),84):
        for jump in range(length):
            if any((a+b*jump)%length for a,b in eqs):continue
            if all(len({(a+b*jump)%length for a,b in vs})==len(vs) for vs in (labels,heads)):
                return length
    return None


def largest_bucket(labels,heads,eqs,p):
    dim=len(labels[0])
    basis={}
    def reduce(row):
        row=[v%p for v in row]
        for j in sorted(basis):
            if row[j]:
                k=row[j]
                row=[(a-k*b)%p for a,b in zip(row,basis[j])]
        return tuple(row)
    for raw in eqs:
        row=reduce(raw)
        j=next((i for i,v in enumerate(row) if v),None)
        if j is not None:
            inv=pow(row[j],-1,p)
            basis[j]=tuple(a*inv%p for a in row)
        if len(basis)==dim:return max(len(labels),len(heads))
    return max(max(Counter(reduce(v) for v in vs).values()) for vs in (labels,heads))


def abelian_component(labels,heads,eqs):
    spans=list(range(max(len(labels),len(heads)),84))
    for p in PRIMES:
        if not any(n%p==0 for n in spans):continue
        bucket=largest_bucket(labels,heads,eqs,p)
        spans=[n for n in spans if n%p or n//p>=bucket]
        if not spans:break
    return spans


def possible(word,ct,mode):
    for labels,heads,eqs in charts(word,ct,mode):
        if mode=='space':
            if clock_component(labels,heads,eqs) is None:return False
        elif not abelian_component(labels,heads,eqs):return False
    return True


def main():
    source=HERE.parent/'data/corpus.json'
    quote=HERE/'naugam_transcribing_scan.json'
    obj=json.loads(source.read_bytes())
    text=json.loads(quote.read_bytes())['quote'].replace('\n',' ')
    rows=[p[1:] for p in obj['full'].values()]
    rng=random.Random(1856)
    plants=[]
    for mode in ('space','all','product'):
        word=text[3:106]
        order=rng.sample(range(83),83)
        group_size=81 if mode=='product' else 83
        chars=sorted(set(word))
        heads=dict(zip(chars,rng.sample(range(group_size),len(chars))))
        steps={a:(2 if a==' ' else 1) if mode=='space' else rng.randrange(group_size) for a in chars}
        def plus(a,b):
            return ((a//9+b//9)%9)*9+(a%9+b%9)%9 if mode=='product' else (a+b)%group_size
        t=0
        ct=[]
        for a in word:
            ct.append(order[plus(heads[a],t)])
            t=plus(t,steps[a])
        assert possible(word,ct,'all')
        if mode=='space':assert space_only(word,ct) and possible(word,ct,'space')
        plants.append(dict(mode=mode,key_sha256=sha256(json.dumps([order,heads,steps],sort_keys=True).encode()).hexdigest()))
    out={}
    for tag,data in [('target',rows),('rotated',[p[len(p)//2:]+p[:len(p)//2] for p in rows])]:
        group=[]
        for name,ct in zip(obj['names'],data):
            scores=dict(marker=[],space=[],abelian=[])
            for i in range(len(text)-len(ct)+1):
                word=text[i:i+len(ct)]
                if space_only(word,ct):scores['marker'].append(i)
                if possible(word,ct,'space'):scores['space'].append(i)
                if possible(word,ct,'all'):scores['abelian'].append(i)
            group.append(dict(panel=name,placements=len(text)-len(ct)+1,**scores))
        out[tag]=group
    return dict(results=out,plants=plants,seed=1856,coords='raw[1:end); zero-based normalized source offsets',
                hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in (source,quote,Path(__file__))})


if __name__=='__main__':
    print(json.dumps(main(),separators=(',',':')))
