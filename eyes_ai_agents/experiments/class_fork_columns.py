"""Few shared branching columns in a common-reset binary class history tree."""
import hashlib
import itertools
import json
from functools import lru_cache
from pathlib import Path
import random

HERE=Path(__file__).resolve().parent
def solve(rows,mode,horizon=None,extra=0):
    n=len(rows);allmask=(1<<n)-1
    # Raw offsets; bodies supplied with raw0 still present but never used.
    deadlines={}
    for i,j in itertools.combinations(range(n),2):
        limit=min(len(rows[i]),len(rows[j]))
        deadlines[i,j]=next((t for t in range(1,limit-1) if rows[i][t]==rows[j][t+1] or rows[j][t]==rows[i][t+1]),10000)
    assert max(deadlines.values())<10000
    @lru_cache(None)
    def due(mask):
        return min((v for (i,j),v in deadlines.items() if mask&(1<<i) and mask&(1<<j)),default=10000)
    @lru_cache(None)
    def cuts(mask,t):
        parts={}
        for i,row in enumerate(rows):
            if mask&(1<<i):parts[row[t]]=parts.get(row[t],0)|(1<<i)
        gs=list(parts.values())
        if mode=='singleton':
            return tuple({min(g,mask^g) for g in gs if g!=mask})
        subs=[0]
        for g in gs:subs += [x|g for x in subs]
        return tuple(sorted({min(g,mask^g) for g in subs if 0<g<mask}))
    @lru_cache(120000)
    def fits(mask,dates):
        if mask.bit_count()<=1:return True
        if not dates or mask.bit_count()>2**len(dates) or due(mask)<dates[0]:return False
        t,*rem=dates;tail=tuple(rem)
        return fits(mask,tail) or any(fits(g,tail) and fits(mask^g,tail) for g in cuts(mask,t))
    # Enumerate schedules by earliest completion at the information lower bound.
    k=(n-1).bit_length()
    k+=extra
    if horizon is None:horizon=max(deadlines.values())
    best=[];tested=0
    for last in range(k,horizon+1):
        for prefix in itertools.combinations(range(1,last),k-1):
            dates=prefix+(last,);tested+=1
            if dates[0]>due(allmask):continue
            if fits(allmask,dates):best.append(dates)
        if best:break
    def trace(mask,dates):
        if mask.bit_count()<2:return []
        t,*rem=dates;tail=tuple(rem)
        if fits(mask,tail):return trace(mask,tail)
        g=next(g for g in cuts(mask,t) if fits(g,tail) and fits(mask^g,tail))
        if mode=='singleton':
            active=[i for i in range(n) if mask>>i&1]
            if not any(sum(1<<j for j in active if rows[j][t]==rows[i][t])==g for i in active):g=mask^g
        return [(t,mask,g)]+trace(g,tail)+trace(mask^g,tail)
    example=trace(allmask,best[0]) if best else None
    if example:
        histories=[0]*n
        for t in range(1,max(map(len,rows))-1):
            before=histories[:]
            for i in range(n):
                bit=any(when==t and g&(1<<i) for when,_,g in example)
                histories[i]=2*before[i]+bit
            for i,j in itertools.combinations(range(n),2):
                if before[i]==before[j] and t<min(len(rows[i]),len(rows[j])) and rows[i][t]==rows[j][t]:
                    assert histories[i]==histories[j]
                if deadlines[i,j]==t:assert histories[i]!=histories[j]
    return dict(columns_tested=k,earliest=best,example=example,tested=tested,deadlines={f'{i}-{j}':v for (i,j),v in deadlines.items()})
def main():
    source=HERE.parent/'data/corpus.json';data=json.loads(source.read_bytes());rows=list(data['full'].values())
    answer={mode:solve(rows,mode) for mode in ('binary','singleton')}
    rng=random.Random(1891);rename=rng.sample(range(83),83)
    for mode in answer:
        assert solve([[rename[c] for c in r] for r in rows],mode)==answer[mode]
    if not answer['singleton']['earliest']:
        answer['singleton_five']=solve(rows,'singleton',32,1)
    # Independent physical plant: one trigger head, both permutations send
    # every readable head to a reserve position. Four columns encode nine
    # distinct class words, with ordinary letters everywhere thereafter.
    root=rng.sample(range(83),83);moves=[]
    for _ in range(2):
        destinations=rng.sample(range(37,83),37)
        rest=sorted(set(range(83))-set(destinations));rng.shuffle(rest)
        moves.append(destinations+rest)
    plant=[]
    for i in range(9):
        deck=root[:];out=[-1]
        for t in range(1,601):
            bit=(i>>(t-1))&1 if t<=4 else 0
            h=0 if bit else rng.randrange(1,37)
            out.append(deck[h]);new=deck[:]
            for j,pos in enumerate(moves[bit]):new[pos]=deck[j]
            deck=new
        plant.append(out)
    gate=solve(plant,'singleton',4)
    assert gate['earliest']==[(1,2,3,4)]
    return dict(plant=gate,plantkey=hashlib.sha256(bytes(root+moves[0]+moves[1])).hexdigest(),results=answer,names=data['names'],frame='common reset raw1; four allowed unequal-class positions through the final pair deadline; five singleton columns tested through raw32 if four fail; all body cells checked for pair split deadlines; all previously exposed',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))})
if __name__=='__main__':print(json.dumps(main()))
