from itertools import combinations,product
from collections import Counter
import json
from pathlib import Path
from hashlib import sha256
P=Path(__file__)
src=P.parent.parent/'data/corpus.json'
data=json.loads(src.read_bytes())['full']
anchors=[('W1',50),('W1',80),('E2',55),('E2',90)]
def aligned(rows):
    return [dict(enumerate(rows[k][a-18:a+16],-18)) for k,a in anchors]
def check(track,edits,bits,one=True):
    # Between different class choices the relative labeling is fixed.
    for i,j in combinations(range(4),2):
        f={};g={};diff=[]
        for t in range(-18,16):
            x,y=track[i][t],track[j][t]
            if t not in edits or (one and bits[t][i] and bits[t][j]):
                if f.setdefault(x,y)!=y or g.setdefault(y,x)!=x:return False
            elif bits[t][i]!=bits[t][j]:
                if (x,y) in f.items():return False
                f={};g={}
    return True
def enumerate_cases(rows,one=True):
    track=aligned(rows)
    for edits in combinations(range(16),2):
        for a,b in product(product(range(2),repeat=4),repeat=2):
            # W1[62:66) also at [-18:-14) of second copy, may be a shared trigger there.
            bits=dict(zip(edits,[a,b]))
            if check(track,edits,bits,one):yield edits,bits
if __name__=='__main__':
    for one in [True,False]:
        results=list(enumerate_cases(data,one))
        print(one,len(results),Counter(len(set(zip(*bits.values()))) for e,bits in results),Counter(sum(map(sum,bits.values())) for e,bits in results))
        print(sorted(Counter(e for e,b in results).items())[:12])
