"""Combine anonymous policy equalities and optional named-letter cribs, using N420 body coordinates."""
import hashlib
import itertools
import json
from pathlib import Path
import sys
from collections import defaultdict

here=Path(__file__).resolve().parent
repo=here.parent
sys.path.insert(0,str(repo))
from experiments.switched_symbol_classes.run import close, observations

corpus=repo/"data/corpus.json"
policyfile=here/"xgak_policy_closure/result.json"
repairfile=here/"single_group_repairs/result.json"
rows={n:v[1:] for n,v in json.loads(corpus.read_bytes())["full"].items()}
assert sum(map(len,rows.values()))==1027
full=next(p["groups"] for p in json.loads(policyfile.read_bytes())["policies"] if p["name"]=="full139")
policies={"none":[],"full139":full}
for answer in json.loads(repairfile.read_bytes())["answers"]:
    i=answer["group"]
    parts=answer["parts"]
    isolated=next(part[0] for part in parts if len(part)==1)
    name="split_"+"_".join(map(str,isolated))
    policies[name]=full[:i]+full[i+1:]+parts

def check(rows,size,groups,cribs,common,predictions=None,learned=None):
    obs,_=observations(rows,size,[],{})
    pos={(n,t):i for i,(n,t) in enumerate((n,t) for n,row in rows.items() for t in range(len(row)))}
    ids=list(range(len(pos)))
    def root(i):
        while ids[i]!=i:
            ids[i]=ids[ids[i]]
            i=ids[i]
        return i
    def merge(cells):
        if cells:
            r=root(pos[tuple(cells[0])])
            for c in cells[1:]:ids[root(pos[tuple(c)])]=r
    for group in groups:merge(group)
    letters=defaultdict(list)
    for n,start,word in cribs:
        for i,ch in enumerate(word):letters[ch].append((n,start-1+i))
    for cells in letters.values():merge(cells)
    merged=defaultdict(list)
    for cell,i in pos.items():merged[root(i)].append(cell)
    groups=[g for g in merged.values() if len(g)>1]
    anchors=[(obs(g[0]),obs(c)) for g in groups for c in g[1:]]
    if common:
        names=list(rows)
        base=obs((names[0],0))-rows[names[0]][0]
        for n in names[1:]:
            off=obs((n,0))-rows[n][0]
            anchors.extend((base+s,off+s) for s in range(size))
    result=close(rows,groups,size,anchors,[])
    if result["status"]!="NO_COLLISION":return result["status"]
    # Recover all derived slot equalities and test explicit distinct named letters.
    links={}
    def leader(node):
        while node in links:
            node=links[node]
        return node
    for a,b,_ in result["trace"]:
        u,v=leader(a),leader(b)
        if u!=v:links[max(u,v)]=min(u,v)
    slots=[leader(obs(cells[0])) for cells in letters.values()]
    if learned is not None:
        same=defaultdict(list)
        for c in pos:same[leader(obs(c))].append(c)
        learned.extend(g for g in same.values() if len({root(pos[c]) for c in g})>1)
    if predictions is not None and len(set(slots))==len(slots):
        mapped=dict(zip(slots,letters))
        direct={root(pos[c]) for cells in letters.values() for c in cells}
        for c,i in pos.items():
            value=mapped.get(leader(obs(c)))
            if value is not None and root(i) not in direct:
                predictions.append([c[0],c[1]+1,value])
    return "NAMED_COLLISION" if len(set(slots))!=len(slots) else "OPEN"

sampo=[(n,t,"Sampo") for n,t in [("W2",20),("E3",26),("W3",25),("W3",75),("W3",93)]]
short=[("W2",1,"TheretogainthemagicSampo,")]
long=[("W2",1,"TheretogainthemagicSampo,Theretoseethelidincolors.Ilmarinengavethisanswer:HardindeedtoseizetheSampo,N")]
cases={"blank":[],"W2line":short,"5Sampo":sampo,"joint":short+sampo,"continuation":long}
if __name__=="__main__":
    # Known reversible deck, two private entries, several words with tied and untied cells.
    text={"a":"abacabab","b":"bbacabba"}
    tests=0
    for common in (False,True):
        synthetic={}
        for n,word in text.items():
            deck=list(range(5)) if n=="a" or common else [4,1,3,2,0]
            out=[]
            for ch in word:
                q="abc".index(ch)
                out.append(deck[q])
                deck=deck[q+1:]+deck[:q+1]
            synthetic[n]=out
        assert check(synthetic,5,[],[(n,1,w) for n,w in text.items()],common)=="OPEN"
        tests+=1
    assert check({"a":[1,2,1],"b":[2,1,0]},3,[],[("a",1,"abc"),("b",1,"abc")],False)=="COLLISION"
    results={}
    for p,groups in policies.items():
        results[p]={}
        for c,crib in cases.items():
            results[p][c]=[check(rows,83,groups,crib,common) for common in (False,True)]
        print(p,results[p],flush=True)
    extra={}
    for p,groups in policies.items():
        if p=="full139":continue
        inferred=[]
        check(rows,83,groups,short+sampo,True,inferred)
        extra[p]=inferred
        print(p,"additional letters",len(inferred),inferred[:25])
    files=[corpus,policyfile,repairfile,Path(__file__),here/"switched_symbol_classes/run.py"]
    (here/"anonymous_crib_transport.json").write_text(json.dumps(dict(results=results,extra_common_joint=extra,
        columns=["private entry","common entry"],scope="raw1 body; corpus raw0, crib starts raw0; repair names retain archived body index",
        controls=tests+1,hashes={str(p.relative_to(repo)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),indent=2))
