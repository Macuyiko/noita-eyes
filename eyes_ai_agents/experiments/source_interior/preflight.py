"""Optional-first-center mechanics and exact tiny source-policy systems."""
import itertools
import json
import random
from pathlib import Path
import model


def literal(deck,k,row):
    d=list(deck);out=[];sides=[]
    for c in row:
        i=d.index(c);out.append(i);sides.append(i<k);d.pop(i);d.insert(k,c)
    return out,sides


def counted(deck,k,row,sides):
    initial={c:i for i,c in enumerate(deck)};H=deck[k];last={};out=[]
    for t,c in enumerate(row):
        if t==0 and c==H:
            out.append(k);last[c]=0;continue
        if c in last:
            u=last[c]
            if u==t-1 or sides[t]!=sides[u+1]:return None
            count=sum(u<v<t-1 and sides[v+1]==sides[t] for v in last.values())
        else:
            if sides[t]!=(sides[0] if c==H else initial[c]<k):return None
            count=sum(v<t-1 and sides[v+1]==sides[t] for v in last.values())
            if t and H not in last and c!=H:count+=sides[0]==sides[t]
            count+=sum(x!=c and x not in last and (initial[c]<p<k or k<p<initial[c]) for x,p in initial.items())
        slot=k-1-count if sides[t] else k+1+count
        if not 0<=slot<len(deck):return None
        out.append(slot);last[c]=t
    return out


def mechanics():
    cases=0;identity=0
    for deck in itertools.permutations(range(4)):
        for k in range(4):
            for row in itertools.product(range(4),repeat=4):
                if any(a==b for a,b in zip(row,row[1:])):continue
                slots,sides=literal(deck,k,row)
                assert counted(deck,k,row,sides)==slots
                for bits in itertools.product([False,True],repeat=4):
                    result=counted(deck,k,row,bits)
                    if result is not None:
                        assert result==slots
                        assert all(bits[t]==sides[t] for t in range(4) if not (t==0 and row[0]==deck[k]))
                cases+=1;identity+=row[0]==deck[k]
    assert (cases,identity)==(10368,2592)
    return {'key_streams':cases,'first_center_identity':identity}


def oracle(rows):
    for deck in itertools.permutations(range(4)):
        for k in range(4):
            support=set()
            for row in rows:support.update(literal(deck,k,row)[0])
            if len(support)<=3:return True
    return False


def main():
    details={'mechanics':mechanics(),'cases':[]};rng=random.Random(2026103083)
    for i in range(32):
        if i%2==0:
            deck=rng.sample(range(4),4);k=rng.randrange(4)
            S=[k]+rng.sample([p for p in range(4) if p!=k],2);rows=[]
            for _ in range(4):
                d=list(deck);row=[d[k]]
                for _ in range(11):
                    c=d.pop(rng.choice(S[1:]));d.insert(k,c);row.append(c)
                rows.append(row)
        else:
            rows=[]
            for first in range(4):
                row=[first]
                for _ in range(11):row.append(rng.choice([x for x in range(4) if x!=row[-1]]))
                rows.append(row)
        truth=oracle(rows);fit=model.solve(rows,4,3,i)
        assert fit['status'] in ['OPTIMAL','FEASIBLE','INFEASIBLE']
        assert truth==bool(fit['key'])
        if fit['key']:
            q=fit['key']
            for row,returned in zip(rows,q['prefix_slots']):
                assert literal(q['deck'],q['depth'],row)[0]==returned and set(returned)<=set(q['active'])
        details['cases'].append({'index':i,'rows':rows,'oracle':truth,'fit':fit})
    out=Path(__file__).resolve().parent/'results';out.mkdir(exist_ok=True)
    with (out/'preflight.json').open('x',encoding='utf-8') as f:json.dump(details,f,indent=2)
    print('PASS10368mechanics/2592initialidentities;',sum(c['oracle'] for c in details['cases']),'SAT',sum(not c['oracle'] for c in details['cases']),'UNSATtinyoracles.')


if __name__=='__main__':main()
