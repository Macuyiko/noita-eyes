from collections import Counter
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]

def encrypt(word,key):
    deck=list(range(83));out=[];states=[]
    for p in word:
        deck=[deck[i] for i in key[p]];out.append(deck[0]);states.append(deck[:])
    return out,states

rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
assert sum(map(len,rows.values()))==1036
P=[(i+1)%83 for i in range(83)];Q=P[:]
Q[0],Q[2],Q[4]=P[2],P[4],P[0]
R=[(i+5)%83 for i in range(83)];key={'A':P,'B':Q,'C':R}
words=[['A']+['C']*13,['B']+['C']*13]
encoded=[encrypt(w,key) for w in words];a,b=[x[0] for x in encoded]
assert a[0]!=b[0] and a[1:]==b[1:] and len(a[1:])==13
differences=[sum(x!=y for x,y in zip(s,t)) for s,t in zip(encoded[0][1],encoded[1][1])]
assert differences==[3]*14
keypath=HERE/'counterexample_key.json';keypath.write_text(json.dumps(key,indent=2)+'\n')
maps=dict(H3=dict(zip(rows['E4'][68:102],rows['W4'][71:105])),
          H5=dict(zip(rows['W1'][29:57],rows['E2'][34:62])))
inv={v:k for k,v in maps['H5'].items()}
left=[63,inv[63],maps['H3'][inv[63]]]
right=[63,maps['H3'][63],inv[maps['H3'][63]]]
assert left==[63,13,60] and right==[63,31,49]
counts=[]
for start in [0,1]:
    for d in [60,83,105,119,124,136,137]:
        pairs=sum(sum(len(row)-start-lag for lag in range(d,len(row)-start,d)) for row in rows.values())
        counts.append(dict(start_raw=start,period=d,eligible_pairs=pairs))
files=['data/corpus.json','experiments/resync_review/PLAN.md','experiments/resync_review/run.py',
       'experiments/resync_review/counterexample_key.json','experiments/periodic_and_group_clock_audit/RESULTS.md',
       'experiments/high_period_ic_and_structured_poly/RESULTS.md']
out=dict(hashes={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in files},
    counterexample=dict(words=words,outputs=[a,b],hidden_state_differences=differences),
    commuting_square=dict(left=left,right=right),period_pairs=counts)
(HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(dict(counterexample=out['counterexample'],square=out['commuting_square'],pairs=counts),indent=2))
