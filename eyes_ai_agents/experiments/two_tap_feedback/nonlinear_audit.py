"""Independent equation-rank and forward replay audit of nonlinear lag tables."""
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from numba import njit

from audit import HERE,ROOT,P,INV,policies,differences


@njit
def rank(a):
    m=a.copy()%P
    r=0
    for c in range(m.shape[1]):
        j=r
        while j<len(m) and not m[j,c]:
            j+=1
        if j==len(m):
            continue
        row=m[j].copy()
        m[j]=m[r]
        m[r]=row
        inv=INV[m[r,c]]
        for j in range(r+1,len(m)):
            if m[j,c]:
                factor=m[j,c]*inv%P
                for t in range(c,m.shape[1]):
                    m[j,t]=(m[j,t]-factor*m[r,t])%P
        r+=1
        if r==len(m):
            break
    return r


def matrix(eq,lag=0,scalar=0):
    m=np.zeros((len(eq),(3 if lag==0 else 2)*P),np.int64)
    for i,(x,y,u,v,w,z) in enumerate(eq):
        if not lag:
            pairs=((x,y,1),(P+u,P+v,-1),(2*P+w,2*P+z,-1))
        elif lag==1:
            pairs=((x,y,1),(P+u,P+v,-1),(w,z,-scalar))
        else:
            pairs=((x,y,1),(P+w,P+z,-1),(u,v,-scalar))
        for a,b,sign in pairs:
            m[i,a]+=sign
            m[i,b]-=sign
    return m


def literal(rows,f,g,q):
    inv={value:x for x,value in enumerate(q)}
    assert len(inv)==P
    code={}
    for name,word in rows.items():
        prefix=word[:2]
        out=[]
        for i in range(2,len(word)):
            y,z=word[i-1],word[i-2]
            a=(q[word[i]]-f[y]-g[z])%P
            out.append(a)
            prefix.append(inv[(a+f[prefix[-1]]+g[prefix[-2]])%P])
        assert prefix==word
        code[name]=out
    return code


def main():
    src=ROOT/"data/corpus.json"
    coords=ROOT/"experiments/marker_policy_dependence/result.json"
    actual=json.loads(src.read_bytes())["full"]
    assert sum(map(len,actual.values()))==1036
    windows=json.loads(coords.read_bytes())["maximal"]
    scalar=HERE/"result.json"
    plants=json.loads(scalar.read_bytes())["results"]
    files=(HERE/"construct_result.json",HERE/"one_table_result.json")
    data,one=[json.loads(p.read_bytes()) for p in files]
    for r in (data,one):
        assert all(sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in r["hashes"].items())
    report={}
    for name,key in data["results"].items():
        gap=int(name[:2])
        rows=plants[f"joint{gap}_plant"]["data"] if name.endswith("plant") else actual
        ties=policies(windows,gap,True)
        train=ties[:-8] if name.endswith("prefix") else ties
        mat=matrix(differences(rows,train))
        r=rank(mat)
        assert r==key["rank"] and r-rank(mat[:,P:])==key["projected"]
        assert "q" in key
        code=literal(rows,key["f"],key["g"],key["q"])
        assert all(len({code[n][i-2] for n,i in tie})==1 for tie in train)
        if name.endswith("prefix"):
            replay=[[code[n][i-2] for n,i in g] for g in ties[-8:]]
            assert replay==key["reserved"]
            forced=[]
            for group in ties[-8:]:
                extra=matrix(differences(rows,[group]))
                forced.append(rank(np.vstack((mat,extra)))==r)
            report[name]=dict(forced=forced,hit=sum(len(set(v))==1 for v in replay))
    checked=0
    for name,modes in one["results"].items():
        gap=11 if "11" in name else 12 if "12" in name else None
        rows=plants[name].get("data",actual)
        eq=differences(rows,policies(windows,gap,not name.startswith("gap")))
        for lag,items in modes.items():
            for item in items:
                mat=matrix(eq,int(lag),item["scalar"])
                r=rank(mat)
                assert r-rank(mat[:,P:])==item["rank"]
                if item["collision"]:
                    a,b=item["collision"]
                    extra=np.zeros((1,2*P),np.int64)
                    extra[0,a]=1
                    extra[0,b]=-1
                    assert rank(np.vstack((mat,extra)))==r
                    checked+=1
    print(report,"verified one-table collisions",checked)
    paths=(src,coords,scalar,HERE/"audit.py",Path(__file__),*files)
    payload=dict(reserved=report,collisions=checked,
                 hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths})
    (HERE/"nonlinear_audit.json").write_text(json.dumps(payload,indent=2)+"\n")


if __name__=="__main__":
    main()
