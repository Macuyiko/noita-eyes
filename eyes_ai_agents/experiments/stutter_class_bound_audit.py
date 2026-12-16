"""Audit whether the observed E1/W1 reunion forces state equality or a dominant class."""
import hashlib
import itertools
import json
from pathlib import Path
import random

ROOT=Path(__file__).resolve().parents[1]
def trace(row,root,trig,d):
    deck=root.copy()
    heads=[];states=[]
    for c in row:
        states.append(tuple(deck))
        h=deck.index(c);heads.append(h)
        if h in trig:deck[0],deck[d]=deck[d],deck[0]
        deck=deck[1:]+deck[:1]
    states.append(tuple(deck))
    return heads,states

def replay(word,deck,flags,delta):
    # Independent old-to-new physical movement on each read.
    emit=[]
    for h in word:
        emit.append(deck[h])
        nxt=[None]*len(deck)
        for i,c in enumerate(deck):
            j=delta if h in flags and i==0 else 0 if h in flags and i==delta else i
            nxt[(j-1)%len(deck)]=c
        deck=nxt
    return emit

def compose(p,q):return [p[j] for j in q]
def product(word,A,B):
    p=list(range(len(A)))
    for c in word:p=compose(p,(A,B)[c])
    return p

def main():
    source=ROOT/'data/corpus.json'
    prior=ROOT/'experiments/faro_mirrors/stutter_key.json'
    witness=json.loads(prior.read_text())['witness'];root=witness['initial'];d=witness['d']
    rows={n:v[1:] for n,v in json.loads(source.read_text())['full'].items()}
    assert sum(map(len,rows.values()))==1027
    original=set(witness['special'])
    training={n:trace(rows[n][:49],root,original,d)[0] for n in ('E1','W1')}
    used=set(training['E1']+training['W1'])
    assert original<=used and len(used)==39
    free=sorted(set(range(83))-used)
    rng=random.Random(1924)
    keys=[];rates=[];heldout=[]
    for i in range(128):
        flags=original|set(rng.sample(free,41-len(original)))
        traces={n:trace(v,root,flags,d) for n,v in rows.items()}
        assert all(traces[n][0][:49]==w for n,w in training.items())
        e,es=traces['E1'];w,ws=traces['W1']
        assert e[35]==w[35] and rows['E1'][35]!=rows['W1'][35]
        assert e[36:49]==w[36:49] and rows['E1'][36:49]==rows['W1'][36:49]
        assert all(es[j]!=ws[j] for j in range(35,50))
        for n,(word,_) in traces.items():assert replay(word,root,flags,d)==rows[n]
        count=sum(sum(h in flags for h in word) for word,_ in traces.values())
        rates.append(count)
        pair=('E4','E5')
        h,st=traces[pair[0]];_,dest=traces[pair[1]]
        # For each observed unequal cell in N1313 followed by a literal run,
        # project the donor's next head through the receiver's actual deck.
        heldout.append([dest[t][h[t]]==rows[pair[1]][t] for t in (24,28,34,37,41)])
        keys.append(hashlib.sha256(bytes(root+[d]+sorted(flags))).hexdigest())
        if i==0:
            demo=dict(root=root,d=d,special=sorted(flags),head36=e[35],raw36_eyes=[rows[n][35] for n in ('E1','W1')],
                unequal_slots=[sum(a!=b for a,b in zip(es[j],ws[j])) for j in range(35,50)],
                raw37_49_heads=e[36:49],class_counts=[1027-count,count],key_hash=keys[0])
    # B is an 83-cycle and conjugating A by powers of B supplies every
    # adjacent transposition; hence A,B generate S83 even though A^2=id.
    A=list(range(83));A[0],A[1]=A[1],A[0];B=list(range(1,83))+[0]
    assert compose(A,B)!=compose(B,A)
    assert product([0,0,1,1],A,B)==product([1,1,0,0],A,B)
    path=Path(__file__)
    path.with_suffix('.json').write_text(json.dumps(dict(demo=demo,seed=1924,hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in (path,source,prior)},class1_counts=rates,other_fork_predictions=heldout,key_hashes=keys,coordinates='Raw0 header external, raw1 common reset. Retain all heads in previously fitted E1/W1 raw[1,50); choose remaining flags without looking at other panels. Other E4/E5 checks use actual history; retrospective. All 83 heads readable.')))
    print(demo['head36'],demo['raw36_eyes'],demo['unequal_slots'],demo['class_counts'],min(rates),max(rates),[sum(z[j] for z in heldout) for j in range(5)])
if __name__=='__main__':main()
