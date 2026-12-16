"""Audit a reserve/read collision by folding the explicit card paths in both directions."""
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent


def folds(txt,ct,anchors):
    labels=sorted(set(ct))
    ids={c:i for i,c in enumerate(labels)}
    width=len(ids)
    par=list(range((len(ct)+1)*width))
    def node(t,c):return t*width+ids[c]
    def find(x):
        while par[x]!=x:
            par[x]=par[par[x]]
            x=par[x]
        return x
    def merge(a,b):
        x,y=find(a),find(b)
        if x==y:return False
        par[y]=x
        return True
    heads={}
    for t in anchors:
        q=node(t,ct[t])
        if txt[t] in heads:merge(q,heads[txt[t]])
        else:heads[txt[t]]=q
    while True:
        changed=False
        for direction in (1,-1):
            edges={}
            for t,ch in enumerate(txt):
                for c in labels:
                    u,v=node(t,c),node(t+1,c)
                    if direction==-1:u,v=v,u
                    k=(find(u),ch.lower() in 'aeiou')
                    if k in edges:changed|=merge(v,edges[k])
                    else:edges[k]=v
        if not changed:break
    return [(t,j) for t in range(len(txt)) for j in range(len(txt)) if find(node(t+1,ct[t]))==find(node(j,ct[j]))]


if __name__=='__main__':
    source=HERE/'allomorph_guarded.json'
    core=json.loads(source.read_bytes())['core']
    txt,ct=core['text'],core['ct']
    anchors=list(range(len(ct)))
    t,j=folds(txt,ct,anchors)[0]
    for i in anchors.copy():
        trial=[a for a in anchors if a!=i]
        if (t,j) in folds(txt,ct,trial):anchors=trial
    start=core['raw'][0]
    evidence=dict(postRead=[start+t,ct[t],txt[t]],read=[start+j,ct[j],txt[j]],
                  ties={c:[start+a for a in anchors if txt[a]==c] for c in sorted({txt[a] for a in anchors})},
                  hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))})
    Path(__file__).with_suffix('.json').write_text(json.dumps(evidence,indent=2))
    print(evidence)
