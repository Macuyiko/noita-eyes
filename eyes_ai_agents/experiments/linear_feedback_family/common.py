import hashlib,json,math
from pathlib import Path
from collections import Counter
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results'
MODES=['en_space','en_letters','fi_space','fi_letters'];NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def save(p,x):
    with Path(p).open('x',encoding='utf-8') as f:json.dump(x,f,indent=2);f.write('\n')
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def seed(label):return int.from_bytes(hashlib.sha256(('N123|'+label).encode()).digest()[:8],'big')
def chunks(text,lengths):
    rows=[];at=0
    for n in lengths:rows.append(list(map(int,text[at:at+n])));at+=n
    assert at==len(text);return rows
def codec(rows,a):return [[(v-a*(r[i-1] if i else 0))%83 for i,v in enumerate(r)] for r in rows]
def score(rows,quad,p):
    a=len(p);counts=Counter(v for r in rows for v in r);n=sum(counts.values())
    markov=sum(float(quad[((r[i]*a+r[i+1])*a+r[i+2])*a+r[i+3]]) for r in rows for i in range(len(r)-3))
    prior=-sum(k*math.log(k/(n*p[c])) for c,k in counts.items())
    return dict(total=markov+prior,markov=markov,monogram_prior=prior,chars=n,per_character=(markov+prior)/n)
