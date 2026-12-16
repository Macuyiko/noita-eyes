"""Common circular root for two Naugam stutters; separate later equality evaluation."""
import json
from hashlib import sha256
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from numba import njit
from naugam_common_circle_witness import tape

here=Path(__file__).parent
source=here.parent/"data/corpus.json"
source_keys=here/"naugam_common_circle_minima.json"
east_keys=here/"naugam_east_sites_exact.json"
relations=here/"clock_packet_joint.json"
rows=json.loads(source.read_bytes())["full"]
words=[np.array(rows[n][1:end]) for n,end in [("E1",50),("W1",50),("E4",43),("E5",43)]]

@njit
def grade(deck,a,b,c,d):
    delta=np.abs(tape(deck,a)-tape(deck,b))
    other=np.abs(tape(deck,c)-tape(deck,d))
    edits=np.count_nonzero(delta)+np.count_nonzero(other)
    penalty=np.minimum(np.minimum(delta,83-delta),7).sum()+np.minimum(np.minimum(other,83-other),7).sum()
    return edits,40*edits+penalty

@njit(nogil=True)
def seek(base,a,b,c,d,focus,seed):
    np.random.seed(seed)
    best=base.copy();edits,low=grade(best,a,b,c,d)
    for run in range(32):
        cur=best.copy() if run%6 else base.copy()
        _,curr=grade(cur,a,b,c,d)
        for t in range(12000):
            new=cur.copy()
            label=focus[np.random.randint(len(focus))]
            other=focus[np.random.randint(len(focus))]
            x=np.where(cur==label)[0][0];y=(np.where(cur==other)[0][0]+np.random.randint(-2,3))%83
            if np.random.rand()<0.45:new[x],new[y]=new[y],new[x]
            else:
                if x<y:new[x:y]=cur[x+1:y+1]
                else:new[y+1:x+1]=cur[y:x]
                new[y]=label
            count,score=grade(new,a,b,c,d)
            if count<=14:return new
            if (count,score)<(edits,low):best=new.copy();edits=count;low=score
            if score<=curr or np.random.rand()<np.exp((curr-score)/(0.3+11*(1-t/12000)**2)):
                cur=new;curr=score
    return best

def inspect(root):
    tapes={n:tape(root,np.array(r[1:])).tolist() for n,r in rows.items()}
    edits={n:[i+1 for i,(u,v) in enumerate(zip(tapes[n][:k],tapes[m][:k])) if u!=v]
           for n,m,k in [("E1","W1",49),("E4","E5",42)]}
    edges=json.loads(relations.read_bytes())["results"]["weak"]["edges"]
    votes={}
    for n,i,m,j in edges:
        assert i!=j
        rate=(tapes[n][i-1]-tapes[m][j-1])*pow(j-i,-1,83)%83
        votes.setdefault(f"{n}/{m}",[]).append(rate)
    widths=[];guards=[]
    for rate in range(83):
        heads={(u+t*rate)%83 for r in tapes.values() for t,u in enumerate(r)}
        widths.append(len(heads))
        guards.append(not any((h+1+rate)%83 in heads for h in heads))
    return dict(edits=edits,votes=votes,widths=widths,guards=guards)

if __name__=="__main__":
    old=json.loads(source_keys.read_bytes())["results"]
    seeds=[r["root"] for r in old.values()]+[r["key"]["deck"] for r in json.loads(east_keys.read_bytes())["results"] if "key" in r]
    focus=np.unique(np.concatenate([w[24:] for w in words[:2]]+[w[20:] for w in words[2:]]))
    with ThreadPoolExecutor(max_workers=12) as pool:
        candidates=list(pool.map(lambda i:seek(np.array(seeds[i%len(seeds)]),*words,focus,2001000+i),range(24)))
    chosen=min(candidates,key=lambda d:grade(d,*words))
    r=inspect(chosen)
    totals=[sum(v.count(i) for v in r["votes"].values()) for i in range(83)]
    print(r["edits"],"minimum width",min(r["widths"]),"equalities",max(totals),"joint keys",sum(grade(k,*words)[0]==14 for k in candidates),flush=True)
    results=dict(deck=chosen.tolist(),summary=r,training=[int(grade(d,*words)[0]) for d in candidates],
                 key_hash=sha256(chosen.tobytes()).hexdigest())
    paths=(source,source_keys,east_keys,relations,Path(__file__),here/"naugam_common_circle_witness.py")
    Path(__file__).with_suffix(".json").write_text(json.dumps(dict(results=results,coordinates="Common raw1 reset for all panels; train E1/W1 to raw49 and E4/E5 to raw42 inclusive; select minimum edit count then training cost, stable tie. All 83 normalized S afterwards on full corpus and 37 previously exposed weak ties; no holdout novelty or alphabet cap assumed.",hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in paths})))
