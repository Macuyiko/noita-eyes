import json
from pathlib import Path
from hashlib import sha256
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
W=[('E2',39,'E2',74,32),('E4',57,'E5',58,33),('E4',68,'W4',71,34),('E1',33,'W1',33,17)]
def sha(p):return sha256(p.read_bytes()).hexdigest()
def measure(rows):
    out=[]
    for a,s,b,t,n in W:
        left=rows[a][s:s+n];right=rows[b][t:t+n];f={};r={};ok=True
        for x,y in zip(left,right,strict=True):
            if (x in f and f[x]!=y) or(y in r and r[y]!=x):ok=False
            f[x]=y;r[y]=x
        out.append(dict(isomorphic=ok,literal=left==right,length=n,distinct=len(set(left)),R=n-len(set(left)),fixed=sum(x==y for x,y in f.items()) if ok else None))
    return out
def main():
    corpus=ROOT/'data/corpus.json';control=ROOT/'experiments/isomorph_redundancy/controls.json'
    rows=json.loads(corpus.read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    old=json.loads(control.read_bytes());actual=measure(rows);records=[dict(seed=d['seed'],metrics=measure(d['full'])) for d in old]
    out=dict(actual=actual,controls=records,windows=W,counts=[sum(r['metrics'][i]['isomorphic'] for r in records) for i in range(4)],
             scope='fixed-window audit of existing exposed controls, not new conditional-null evidence',
             hashes={str(p.relative_to(ROOT)):sha(p) for p in [corpus,control,HERE/'CONTROL_AUDIT_PLAN.md',Path(__file__)]})
    (HERE/'control_audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(dict(actual=actual,retained_isomorphs=out['counts'],controls=len(records))))
if __name__=='__main__':main()
