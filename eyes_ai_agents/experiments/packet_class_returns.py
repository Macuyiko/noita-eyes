"""Packet-preserving subset of lag-two-optimal three-class shuffles."""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import permutations, product
import json
import random
import re
from pathlib import Path

from anchor_prediction_symmetry import ROOT, WINDOWS


def rules(n, j):
    return [p for p in permutations(range(n)) if p[j]==3 and
            ((n==4 and p[3]<3 and p[3]!=j) or (n==5 and p[3]==4))]


def profile(rows):
    # State records the previous class and the current position of a tagged
    # card. Integer masses omit 1/3 for the initial class and 1/10 per step.
    states=Counter((j,rows[j][j]) for j in range(3))
    numerators=[]
    for lag in range(1,9):
        hits=0
        following=Counter()
        for (prev,pos),mass in states.items():
            for j,row in enumerate(rows):
                w=mass*(8 if j==prev else 1)
                hits+=w*(j==pos)
                following[j,row[pos]]+=w
        numerators.append(hits)
        states=following
    return numerators


def physical_rows(big,small):
    # Physical read positions 0..59, three labeled banks of width 20.
    banks=[[list(range(j*20,j*20+17)) for j in range(3)]+[list(range(60,77))],
           [list(range(j*20+17,j*20+20)) for j in range(3)]+[list(range(77,80)),list(range(80,83))]]
    out=[]
    for j in range(3):
        row=[-1]*83
        for blocks,perm in zip(banks,(big[j],small[j])):
            for b,d in enumerate(perm):
                for x,y in zip(blocks[b],blocks[d]):
                    row[x]=y
        assert sorted(row)==list(range(83))
        out.append(row)
    return out


def direct(rows, lag):
    hits=0
    for path in product(range(3),repeat=lag+1):
        mass=1
        for a,b in zip(path,path[1:]):
            mass*=8 if a==b else 1
        for x in range(path[0]*20,path[0]*20+20):
            pos=x
            for j in path[:-1]:
                pos=rows[j][pos]
            hits+=mass*(pos//20==path[-1] and pos<60)
    return hits


def lanes(data):
    comps={v:{v} for v in range(83)}
    info={}
    links=[]
    for tag in ('H3','H5','H1'):
        a,i,b,j,n=WINDOWS[tag]
        pairs=Counter(zip(data[a][i:i+n],data[b][j:j+n]))
        for (x,y),c in pairs.items():
            if c>1:
                links.append([tag,x,y])
                joint=comps[x]|comps[y]
                for z in joint:
                    comps[z]=joint
        info[tag]=sorted(comps[26])
    return info,[e for e in links if e[1] in comps[26] and e[2] in comps[26]]


def lane_starts(small,data,labels,raw_start):
    states=list(permutations(labels))
    idx={v:i for i,v in enumerate(states)}
    full=(1<<len(states))-1
    # Backward DP. Unknown-lane reads can choose any of the three class
    # moves. A known-lane read has one possible class for that state.
    reverse={}
    for symbol in [None]+labels:
        incoming=[0]*len(states)
        for i,state in enumerate(states):
            for j,row in enumerate(small):
                if symbol is not None and state[j]!=symbol:
                    continue
                moved=[0]*5
                for src,dst in enumerate(row):
                    moved[dst]=state[src]
                incoming[idx[tuple(moved)]]|=1<<i
        reverse[symbol]=incoming
    cache={}
    roots=full
    private=True
    for panel in data.values():
        good=full
        for x in reversed(panel[raw_start:]):
            symbol=x if x in labels else None
            if symbol is None and good==full:
                continue
            key=(symbol,good)
            if key not in cache:
                before=0
                bits=good
                while bits:
                    bit=bits&-bits
                    before|=reverse[symbol][bit.bit_length()-1]
                    bits-=bit
                cache[key]=before
            good=cache[key]
            if not good:
                break
        roots &= good
        if not good:
            private=False
            break
    return private,roots.bit_count()


def run():
    raw=(ROOT/'data/corpus.json').read_bytes()
    data=json.loads(raw)['full']
    opp=[sum(len(r)-1-l for r in data.values()) for l in range(1,9)]
    obs=[sum(r[t]==r[t+l] for r in data.values() for t in range(1,len(r)-l)) for l in range(1,9)]
    catalog=[]
    for n in (4,5):
        catalog.append([(p,profile(p)) for p in product(*(rules(n,j) for j in range(3)))])
    records=[]
    for i,(_,a) in enumerate(catalog[0]):
        for j,(_,b) in enumerate(catalog[1]):
            num=[17*x+3*y for x,y in zip(a,b)]
            err3=abs(num[2]*opp[2]-obs[2]*1200*10**3)
            records.append((err3,i,j,num))
    def counts(nums):
        return [v*op/(1200*10**lag) for lag,(v,op) in enumerate(zip(nums,opp),1)]
    best=min(rec[0] for rec in records)
    ties=[r for r in records if r[0]==best]
    chosen=ties[0]
    big,small=[catalog[h][chosen[h+1]][0] for h in range(2)]
    rows=physical_rows(big,small)
    for lag in range(1,6):
        assert direct(rows,lag)==chosen[3][lag-1]
    assert all(r[3][0]==0 and Fraction(r[3][1],120000)==Fraction(17,4000) for r in records)
    def summary(group,lag):
        values=[counts(r[3])[lag-1] for r in group]
        return [min(values),max(values)]
    info,edges=lanes(data)
    tagged=set(info['H5'])
    source_raw=(Path(__file__).parent/'naugam_transcribing_scan.json').read_bytes()
    quote=json.loads(source_raw)['quote']
    crib={}
    for mode,text in [('literal',quote.replace('\n',' ')),
                      ('letters',re.sub('[^a-z]','',quote.lower()))]:
        panels={}
        for p,row in data.items():
            bits=[x in tagged for x in row[1:]]
            checks=[]
            for mask in (bits,bits[len(bits)//2:]+bits[:len(bits)//2]):
                ok=[]
                for start in range(len(text)-len(mask)+1):
                    window=text[start:start+len(mask)]
                    yes={c for c,b in zip(window,mask) if b}
                    no={c for c,b in zip(window,mask) if not b}
                    if len(yes)<=3 and not (yes & no):
                        ok.append(start)
                checks.append(ok)
            panels[p]=dict(placements=max(0,len(text)-len(bits)+1),actual=checks[0],rotated=checks[1])
        crib[mode]=panels
    mandatory_mismatches={}
    for tag,(a,i,b,j,n) in WINDOWS.items():
        mandatory_mismatches[tag]=[
            [a,i+t,b,j+t,x,y] for t,(x,y) in enumerate(zip(data[a][i:i+n],data[b][j:j+n]))
            if (x in tagged)!=(y in tagged)]
    # Physical plant checks the backward projection with common start.
    rng=random.Random(1836)
    plant={}
    for panel,real in data.items():
        deck=list(range(83))
        outputs=[0]
        for _ in real[1:]:
            x=rng.randrange(60)
            outputs.append(deck[x])
            nxt=[None]*83
            for idx,dst in enumerate(rows[x//20]):
                nxt[dst]=deck[idx]
            deck=nxt
        plant[panel]=outputs
    assert lane_starts(small,plant,[17,37,57,77,80],1)[1]>0
    assert not lane_starts(small,{'bad':[0,17,17]},[17,37,57,77,80],1)[0]
    starts=[lane_starts(small,data,info['H5'],1) for small,_ in catalog[1]]
    filtered=[r for r in records if starts[r[2]][0]]
    tied_private=[r for r in ties if starts[r[2]][0]]
    tied_shared=[r for r in ties if starts[r[2]][1]]
    return dict(corpus_sha256=sha256(raw).hexdigest(),
                code_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                coordinates='zero-based, body raw[1:end); repeat anchors header-inclusive',
                keys=len(records),observed=obs,opportunities=opp,
                lag3_range=summary(records,3),lag4_range=summary(records,4),
                tied_on_lag3=len(ties),lag4_range_among_ties=summary(ties,4),
                selected_expected=counts(chosen[3]),selected_rules=[big,small],
                selected_key_sha256=sha256(bytes(x for row in rows for x in row)).hexdigest(),
                orbit_containing_26=info,anchor_edges=edges,
                forced_unequal_cells=mandatory_mismatches,
                tagged_body_cells=sum(x in tagged for panel in data.values() for x in panel[1:]),
                transcribing=crib,quote_source_sha256=sha256(source_raw).hexdigest(),
                lane_screen=dict(private_all=len(filtered),shared_all=sum(bool(starts[r[2]][1]) for r in records),
                                 private_lag3_ties=len(tied_private),shared_lag3_ties=len(tied_shared)))


if __name__=='__main__':
    print(json.dumps(run(),indent=2))
