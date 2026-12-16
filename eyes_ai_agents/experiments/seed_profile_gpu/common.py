import hashlib,json,math
from pathlib import Path
from collections import Counter
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results'
MODES=['en_space','en_letters','fi_space','fi_letters'];NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def save(p,value):
    with Path(p).open('x',encoding='utf-8') as f:json.dump(value,f,indent=2);f.write('\n')
def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def seed(label):return int.from_bytes(hashlib.sha256(('N113|'+label).encode()).digest()[:8],'big')
def chunks(values,lengths):
    out=[];at=0
    for n in lengths:out.append(list(map(int,values[at:at+n])));at+=n
    assert at==len(values);return out
def deck(s,orientation):
    state=s;bag=list(range(83));out=[]
    while bag:
        state=(16807*state)%2147483647;i=int(len(bag)*(state*4.656612875e-10))
        out.append(bag[i]);bag[i]=bag[-1];bag.pop()
    return out if orientation==0 else out[::-1]
def decode(rows,initial):
    out=[]
    for row in rows:
        d=list(initial);codes=[]
        for card in row:
            p=d.index(card);assert p>0;codes.append(p-1);d.pop(p);d.insert(0,card)
        out.append(codes)
    return out
def score(rows,quad,p):
    a=len(p);counts=Counter(v for row in rows for v in row);n=sum(counts.values())
    markov=sum(float(quad[((row[j]*a+row[j+1])*a+row[j+2])*a+row[j+3]]) for row in rows for j in range(len(row)-3))
    prior=-sum(k*math.log(k/(n*p[c])) for c,k in counts.items());total=markov+prior
    return dict(total=total,markov=markov,monogram_prior=prior,chars=n,windows=sum(max(0,len(row)-3) for row in rows),per_character=total/n)
