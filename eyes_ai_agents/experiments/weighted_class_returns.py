"""Sharp lag-two collision mass for a Markov class source and fixed-head XGAK."""
from fractions import Fraction as F
from hashlib import sha256
from itertools import permutations, product, accumulate
import json
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parents[1]


def model(weights):
    starts = list(accumulate([0]+[len(w) for w in weights]))
    classes = [list(range(a,b)) for a,b in zip(starts,starts[1:])]
    groups = [i for i,c in enumerate(classes) for _ in c]
    return classes, groups


def build(n,weights,prior,transition):
    classes,group = model(weights)
    k = len(group)
    r = n-k
    assert max(map(len,classes))<=r
    assert all(sum(w)==1 for w in weights+transition) and sum(prior)==1
    ordered = [sorted(zip(w,c),reverse=True) for w,c in zip(weights,classes)]
    rows = []
    lower = F(0)
    for j,c in enumerate(classes):
        size = len(c)
        # All first-input classes land in the same decreasing weight order.
        masses = [sum(prior[i]*transition[i][j]*o[u][0] for i,o in enumerate(ordered)
                      if u<len(o)) for u in range(r)]
        targets = sorted((transition[j][i]*p,x) for i,o in enumerate(ordered)
                         for p,x in o)
        # Least-loaded reserve slots re-enter; within that tail the heavier
        # slots receive the less probable target heads.
        lower += sum(m*p for m,(p,x) in zip(masses[-size:],targets))
        pairs = [(x,k+u) for u,(_,x) in enumerate(ordered[j])]
        pairs += [(n-size+u,x) for u,(_,x) in enumerate(targets[:size])]
        dest = dict(pairs)
        for src_range,dst_range in ((range(k),range(k)),(range(k,n),range(k,n))):
            free = sorted(set(dst_range)-set(dest.values()))
            vacant = [s for s in src_range if s not in dest]
            assert len(vacant)==len(free)
            dest.update(zip(vacant,free))
        row = tuple(dest[s] for s in range(n))
        assert sorted(row)==list(range(n)) and all(row[x]>=k for x in c)
        rows.append(row)
    return lower,rows


def actual_mass(rows,weights,prior,transition):
    classes,group = model(weights)
    outcome = F(0)
    terminal = [[F(0) for _ in classes] for _ in classes]
    for i,c in enumerate(classes):
        for x,wx in zip(c,weights[i]):
            for j,row in enumerate(rows):
                z = row[rows[i][x]]
                if z>=len(group):
                    continue
                k = group[z]
                mass = prior[i]*wx*transition[i][j]*transition[j][k]*weights[k][z-classes[k][0]]
                outcome += mass
                terminal[j][k] += mass
    return outcome,terminal


def tiny():
    cases = []
    for n,weights in ((5,[[F(3,5),F(2,5)],[F(1)]]),
                      (6,[[F(1,4),F(3,4)],[F(2,3),F(1,3)]])):
        classes,group = model(weights)
        guarded = [[r for r in permutations(range(n)) if all(r[x]>=len(group) for x in c)]
                   for c in classes]
        prior=[F(1,3),F(2,3)]
        transition=[[F(3,4),F(1,4)],[F(1,8),F(7,8)]]
        lower,rows=build(n,weights,prior,transition)
        assert actual_mass(rows,weights,prior,transition)[0]==lower
        best=min(actual_mass(key,weights,prior,transition)[0] for key in product(*guarded))
        assert best==lower
        cases.append(dict(n=n,pairs=len(guarded[0])*len(guarded[1]),minimum=str(best)))
    return cases


def lag_mass(rows,trans,lag):
    # Full-key marginal for balanced 20-head classes, uniform letters per
    # class and uniform stationary class mass. Track one emitted card.
    states=initial_card_states(rows)
    for _ in range(lag-1):
        following={}
        for (i,slot),mass in states.items():
            for j,row in enumerate(rows):
                key=(j,row[slot])
                following[key]=following.get(key,F(0))+mass*trans[i][j]
        states=following
    return sum(mass*trans[i][slot//20]/20 for (i,slot),mass in states.items() if slot<60)


def initial_card_states(rows):
    states={}
    for x in range(60):
        key=(x//20,rows[x//20][x])
        states[key]=states.get(key,F(0))+F(1,60)
    return states


def run():
    raw=(ROOT/'data/corpus.json').read_bytes()
    panels=json.loads(raw)['full']
    sites=[(p,t+2) for p,row in panels.items() for t in range(1,len(row)-2) if row[t]==row[t+2]]
    opportunities=sum(len(row)-3 for row in panels.values())
    observed=F(len(sites),opportunities)
    cases={}
    for persistence in (F(1,3),F(3,4),F(4,5)):
        switch=(1-persistence)/2
        trans=[[persistence if i==j else switch for j in range(3)] for i in range(3)]
        weights=[[F(1,20)]*20 for _ in range(3)]
        lower,rows=build(83,weights,[F(1,3)]*3,trans)
        measured,ends=actual_mass(rows,weights,[F(1,3)]*3,trans)
        assert measured==lower==17*switch/400
        if persistence>F(1,3):
            assert all(ends[j][j]==0 for j in range(3))
        rng=random.Random(1835)
        heads=[rng.randrange(60) for _ in range(2000)]
        deck=rng.sample(range(83),83)
        ciphertext=[]
        for x in heads:
            ciphertext.append(deck[x])
            nxt=[None]*83
            for s,label in enumerate(deck):
                nxt[rows[x//20][s]]=label
            deck=nxt
        assert all(a!=b for a,b in zip(ciphertext,ciphertext[1:]))
        for t in range(2,len(heads)):
            x,y,z=heads[t-2:t+1]
            assert (ciphertext[t]==ciphertext[t-2])==(rows[y//20][rows[x//20][x]]==z)
        expected_lags=[]
        for lag in (2,3,4):
            prob=lag_mass(rows,trans,lag)
            if lag==2:
                assert prob==lower
            expected_lags.append(float(prob*sum(len(row)-1-lag for row in panels.values())))
        cases[str(persistence)]=dict(minimum=str(lower),expected=str(opportunities*lower),
                                     expected_lags_2_3_4=expected_lags,
                                     deck_rows_sha256=sha256(bytes(x for row in rows for x in row)).hexdigest())
    minimum=F(17,4000)
    max_same=(observed-minimum)/(observed*(1-F(1,8)))
    return dict(corpus_sha256=sha256(raw).hexdigest(),
                code_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                coordinates='zero-based, body raw[1:end), site gives final cell',
                sites=sites,opportunities=opportunities,small_exhaustive=tiny(),
                observed_lags_2_3_4=[sum(a==b for row in panels.values() for a,b in
                                         zip(row[1:],row[1+d:])) for d in (2,3,4)],
                cases=cases,threshold_same_dominant=str(1-800*observed/17),
                max_same_fraction_if_mean_observed_at_four_fifths=str(max_same))


if __name__=='__main__':
    print(json.dumps(run(),indent=2))
