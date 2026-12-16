import hashlib,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results'
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def save(p,x):
    with Path(p).open('x',encoding='utf-8') as f:json.dump(x,f,indent=2);f.write('\n')
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def seed(s):return int.from_bytes(hashlib.sha256(('N128|'+s).encode()).digest()[:8],'big')
def source_ring():
    path=ROOT/'experiments/herm_source/herm.lua.txt';assert sha(path)=='7f7c525eb2b3716074167ff2ac6c963897b962e86dd3ab9dd33f9a7ccadb0cdb'
    line=next(s for s in path.read_text().splitlines() if 'bdmagick' in s and not s.strip().startswith('--'));ring=''.join(re.findall(r'"([^"\\]*)"',line));assert len(ring)==114 and len(set(ring))==37;return ring
def canonical(rows,N=83):
    labels=[]
    for row in rows:
        for c in row:
            if c not in labels:labels.append(c)
    labels.extend(c for c in range(N) if c not in labels);index={c:i for i,c in enumerate(labels)}
    return [[index[c] for c in row] for row in rows],labels
def encode(ring,order,texts):
    rows=[];traces=[];L=len(ring)
    for text in texts:
        offset=0;row=[];trace=[]
        for char in text:
            before=offset%L;d=next(d for d in range(1,L+1) if ring[(before+d)%L]==char);offset+=d;row.append(order[offset%len(order)]);trace.append([before,d,offset%L])
        rows.append(row);traces.append(trace)
    return rows,traces
def decode(ring,q,rows):
    texts=[];traces=[]
    for row in rows:
        pos=0;previous=0;text=[];trace=[]
        for raw in row:
            d=(q[raw]-previous)%len(q) or len(q);before=pos;pos=(pos+d)%len(ring);char=ring[pos]
            allowed=d<=len(ring) and all(ring[(before+k)%len(ring)]!=char for k in range(1,d))
            text.append(char if allowed else None);trace.append([before,d,pos,allowed]);previous=q[raw]
        texts.append(text);traces.append(trace)
    return texts,traces
