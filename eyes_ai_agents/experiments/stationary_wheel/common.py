import hashlib,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results'
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def save(p,x):
    with Path(p).open('x',encoding='utf-8') as f:json.dump(x,f,indent=2);f.write('\n')
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def seed(s):return int.from_bytes(hashlib.sha256(('N129|'+s).encode()).digest()[:8],'big')
def ring():
    path=ROOT/'experiments/herm_source/herm.lua.txt';assert sha(path)=='7f7c525eb2b3716074167ff2ac6c963897b962e86dd3ab9dd33f9a7ccadb0cdb';line=next(s for s in path.read_text().splitlines() if 'bdmagick' in s and not s.strip().startswith('--'));r=''.join(re.findall(r'"([^"\\]*)"',line));assert len(r)==114;return r
def canonical(rows):
    order=[]
    for row in rows:
        for c in row:
            if c not in order:order.append(c)
    order.extend(c for c in range(83) if c not in order);return [[order.index(c) for c in row] for row in rows],order
def encode(r,order,texts):
    rows=[];traces=[]
    for text in texts:
        offset=0;row=[];trace=[]
        for c in text:
            before=offset%114;d=next(d for d in range(1,115) if r[(before+d)%114]==c);offset+=d;row.append(order[offset%83]);trace.append([before,d,offset%114])
        rows.append(row);traces.append(trace)
    return rows,traces
def decode(r,q,rows):
    G=[next(d for d in range(1,115) if r[(p-d)%114]==r[p]) for p in range(114)];texts=[];traces=[]
    for row in rows:
        op=0;ip=0;text=[];trace=[]
        for v in row:
            d=(q[v]-op)%83 or 83;before=ip;ip=(ip+d)%114;allowed=d<=G[ip];text.append(r[ip] if allowed else None);trace.append([before,d,ip,allowed]);op=q[v]
        texts.append(text);traces.append(trace)
    return texts,traces
