"""Common guarded short clock before and after releasing one simultaneous trigger group."""
from collections import Counter,defaultdict
import hashlib
import json
from pathlib import Path
import random

from short_clock_run_cover import ROOT,types
from ortools.sat.python import cp_model


def special_types(L):
    # q at zero. Ordinary h cannot land an emitted card on q: h-1 != 0.
    allowed=[m for m in range(1<<L) if not m&3 and not m&(((m<<1)|(m>>(L-1)))% (1<<L))]
    return [(L,m) for m in allowed if not any(m!=w and m&w==m for w in allowed)]


def pack(times,trigger,t,cap=83,Lmax=7,extra=()):
    regular=types(Lmax)
    tagged=sum((special_types(n) for n in range(1,Lmax+1)),[]) if trigger is not None else []
    specs=[(False,n,m) for n,m in regular]+[(True,n,m) for n,m in tagged]
    slots=[]
    for i,(tag,n,mask) in enumerate(specs):
        for phase in range(n):
            available=sum(1<<u for u in range(max(times.values(),default=0).bit_length()) if mask>>((phase-u)%n)&1)
            slots.append((i,phase,available))
    required=[(trigger,t),*extra]
    grouped=Counter()
    for c,seen in times.items():
        domain=[]
        for j,(i,p,ok) in enumerate(slots):
            tag,n,m=specs[i]
            if seen & ~ok:continue
            if any(c==label and not(tag and p==date%n) for label,date in required):continue
            domain.append(j)
        if not domain:return False
        grouped[tuple(domain)]+=1
    model=cp_model.CpModel()
    counts=[model.new_int_var(0,1 if tag else cap//n,'num') for tag,n,m in specs]
    model.add(sum(n*v for (_,n,m),v in zip(specs,counts))<=cap)
    if tagged:model.add(sum(counts[len(regular):])==1)
    uses=[[] for _ in slots]
    for domain,multiplicity in grouped.items():
        options=[]
        for j in domain:
            v=model.new_int_var(0,multiplicity,'howmany')
            options.append(v)
            uses[j].append(v)
        model.add(sum(options)==multiplicity)
    for (i,p,ok),vs in zip(slots,uses):
        if vs:model.add(sum(vs)<=counts[i])
    solver=cp_model.CpSolver()
    solver.parameters.num_search_workers=8
    solver.parameters.max_time_in_seconds=10
    st=solver.solve(model)
    if st==cp_model.INFEASIBLE:return False
    assert st in (cp_model.OPTIMAL,cp_model.FEASIBLE),solver.status_name(st)
    return True


def schedules(rows,h):
    dates=range(h)
    def trial(t,c,grp):
        times=defaultdict(int)
        if c is not None:times[c]=0
        for j,row in enumerate(rows):
            for u in range(t if j in grp else h):
                times[row[u]]|=1<<u
        return pack(times,c,t)
    if trial(h,None,[]):yield ('ordinary',)
    for t in dates:
        column=[r[t] for r in rows]
        for c in sorted(set(column)):
            grp=[i for i,v in enumerate(column) if v==c]
            if len(grp)<len(rows) and trial(t,c,grp):yield (t,c,grp)


def longest(rows):
    # Feasibility below is monotone including a no-release prefix.
    lo=0;hi=min(map(len,rows))+1
    while lo+1<hi:
        mid=(lo+hi)//2
        if next(schedules(rows,mid),None) is None:hi=mid
        else:lo=mid
    return lo,list(schedules(rows,lo))


def main():
    source=ROOT/'data/corpus.json'
    data=json.loads(source.read_text())['full']
    rows=[row[1:] for row in data.values()]
    target=longest(rows)
    print('target',target,flush=True)
    resets={start:longest([r[start-1:] for r in rows]) for start in (2,3)}
    assert [t+1 for t in range(min(map(len,rows))) if len({r[t] for r in rows})==1]==[1,2]
    # At the first failing date, allow a second release with the SAME trigger head.
    h=target[0]
    extensions=[]
    for h in range(target[0],0,-1):
        for first in schedules(rows,h):
            if len(first)!=3:continue
            t,c,group=first
            left=[i for i in range(len(rows)) if i not in group]
            for c2 in sorted({rows[i][h] for i in left}):
                grp2=[i for i in left if rows[i][h]==c2]
                def works(end):
                    seen=defaultdict(int,{c:0,c2:0})
                    for i,row in enumerate(rows):
                        for j in range(t if i in group else h if i in grp2 else end):
                            seen[row[j]]|=1<<j
                    return pack(seen,c,t,extra=[(c2,h)])
                if not works(target[0]+1):continue
                end=target[0]+1
                while end<min(map(len,rows)) and works(end+1):end+=1
                extensions.append((t,c,h,c2,grp2,end))
        if extensions:break
    print("second release",extensions)
    rng=random.Random(1916)
    controls=[]
    for _ in range(3):
        order=rng.sample(range(6),6)
        other=[sum((r[16*j:16*j+16] for j in order),[])+r[96:] for r in rows]
        controls.append((order,longest(other)))
        print('control',controls[-1][1][0],flush=True)
    # Independent exhaustive tiny-chart check, arbitrary fixed q, arbitrary ordinary permutation.
    import itertools
    for _ in range(100):
        histories=[[rng.randrange(4) for _ in range(5)] for _ in range(2)]
        t=rng.randrange(5);c=histories[0][t]
        times=defaultdict(int,{c:0})
        for row in histories:
            for u in range(t if row[t]==c else 5):times[row[u]]|=1<<u
        actual=False
        for a in itertools.permutations(range(4)):
            if any(a[a[a[i]]]!=i and a[a[i]]!=i for i in range(4)):continue
            # At time zero deck labels can be used as slot names without loss.
            for q in range(4):
                slot=q
                for u in range(t):slot=a[slot]
                if slot!=c:continue
                inv=[a.index(j) for j in range(4)]
                H=set()
                for eye,mask in times.items():
                    g=eye
                    for u in range(5):
                        if mask>>u&1:H.add(g)
                        g=inv[g]
                if q not in H and all(inv[g] not in H|{q} for g in H):actual=True
        assert pack(times,c,t,4,3)==actual
    # Planted multi-panel traces with a proper first split, known common root.
    plants=[]
    for seed in range(12):
        rr=random.Random(191600+seed)
        deck=rr.sample(range(83),83)
        a=[i//7*7+(i%7+1)%7 if i<77 else i for i in range(83)]
        q=0;heads=[i for i in range(2,77,7)]+[i for i in range(4,77,7)]
        special=rr.sample(range(83),83)
        j=special.index(q);special[1],special[j]=special[j],special[1]
        tim=defaultdict(int);t=5
        for panel in range(9):
            root=deck[:]
            for u in range(24):
                g=q if u==t and panel<4 else rr.choice(heads)
                y=root[g]
                if panel>=4 or u<t:tim[y]|=1<<u
                if g==q:trigger=y
                root=[root[i] for i in (special if g==q else a)]
        tim.setdefault(trigger,0)
        assert pack(tim,trigger,t)
        plants.append(hashlib.sha256(bytes(deck+a+special+heads+[q])).hexdigest())
    path=Path(__file__)
    path.with_suffix('.json').write_text(json.dumps(dict(target=target,resets=resets,second_release=extensions,controls=controls,tiny=100,plants=plants,panels=list(data),coordinates='raw1 common start; horizons count body cells, release time zero-based within body. Exposed corpus.',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,path,path.with_name('short_clock_run_cover.py'))})))
if __name__=='__main__':main()
