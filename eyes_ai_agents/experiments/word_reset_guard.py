"""Optional per-length separator, arbitrary per-age alphabet, identical clock reset."""
from hashlib import sha256
from pathlib import Path
import itertools,json,random
from pysat.card import CardEnc
from pysat.solvers import Cadical195

def tree(rows):
    nodes=[{}];depth=[0]
    for w in rows:
        k=0
        for c in w:
            if c not in nodes[k]:
                nodes[k][c]=len(nodes);depth.append(depth[k]+1);nodes.append({})
            k=nodes[k][c]
    return nodes,depth

def solve(rows,n,budget,pins=()):
    nodes,depth=tree(rows);h=max(depth);base=n*h
    def letter(j,c):return 1+j*n+c
    def sep(j,c):return base+1+j*n+c
    top=2*base;cnf=[]
    for j in range(h):
        mk=[sep(j,c) for c in range(n)]
        if j==0:cnf.extend([[-v] for v in mk])
        else:
            enc=CardEnc.atmost(mk,1,top_id=top)
            cnf.extend(enc.clauses);top=enc.nv
        for c in range(n):
            cnf.extend([[-letter(j,c),-sep(j,c)],[-sep(j,c),-letter(0,c)]])
            if j+1<h:cnf.extend([[-letter(j,c),-letter(j+1,c)],[-letter(j,c),-sep(j+1,c)]])
    reached=[]
    for t in depth:
        reached.append(list(range(top+1,top+t+2)));top+=t+1
    cnf.append([reached[0][0]])
    for k,node in enumerate(nodes):
        for c,u in node.items():
            for j,q in enumerate(reached[k]):
                cnf.extend([[-q,letter(j,c),sep(j,c)],[-q,-letter(j,c),reached[u][j+1]],[-q,-sep(j,c),reached[u][0]]])
    for j,c,present in pins:cnf.append([sep(j,c) if present else -sep(j,c)])
    with Cadical195(bootstrap_with=cnf) as sat:
        sat.conf_budget(budget);ok=sat.solve_limited()
        ans=dict(status=ok,conflicts=sat.accum_stats()['conflicts'])
        if ok:
            vs=set(sat.get_model())
            chars=[{c for c in range(n) if letter(j,c) in vs} for j in range(h)]
            marks=[next((c for c in range(n) if sep(j,c) in vs),None) for j in range(h)]
            for j,s in enumerate(chars):
                assert marks[j] not in s|chars[0]
                if j+1<h:assert not(s&chars[j+1]) and marks[j+1] not in s
            cuts=[]
            for row in rows:
                j=0;sites=[]
                for t,c in enumerate(row):
                    if c==marks[j]:sites.append(t);j=0
                    else:assert c in chars[j];j+=1
                cuts.append(sites)
            ans.update(markers=marks,letters=[sorted(v) for v in chars],cuts=cuts)
    return ans

def planted(rows):
    rng=random.Random(2014);nodes,depth=tree(rows);h=max(depth);age=[0]*len(nodes)
    labels=list(range(83));rng.shuffle(labels)
    marks=[None]+[rng.choice(labels[76:]) for _ in range(h)]
    code={}
    for k,node in enumerate(nodes):
        choices=rng.sample(labels[(age[k]%2)*38:(age[k]%2+1)*38],len(node))
        if age[k] and node and rng.randrange(4)==0:choices[0]=marks[age[k]]
        for (c,u),x in zip(node.items(),choices):
            code[k,c]=x;age[u]=0 if x==marks[age[k]] else age[k]+1
    out=[]
    for row in rows:
        k=0;w=[]
        for c in row:w.append(code[k,c]);k=nodes[k][c]
        out.append(w)
    return out

if __name__=="__main__":
    folder=Path(__file__).parent
    files=[folder.parent/'data/corpus.json',Path(__file__)]
    raw=json.loads(files[0].read_bytes())['full'];body=[r[1:] for r in raw.values()]
    out={}
    for tag,rows in [('control',planted(body)),('raw1',body),('raw0',list(raw.values()))]:
        checks={}
        for h in [16,24,32,48,72,100,137]:
            checks[h]=solve([r[:h] for r in rows],83,60000)
            print(tag,h,checks[h]['status'],flush=True)
            if checks[h]['status'] is False:
                lo=max([0]+[k for k,v in checks.items() if v['status'] is True]);hi=h
                while hi-lo>1:
                    mid=(lo+hi)//2
                    checks[mid]=solve([r[:mid] for r in rows],83,120000)
                    if checks[mid]['status'] is None:break
                    if checks[mid]['status']:lo=mid
                    else:hi=mid
                print('bound',lo,hi,flush=True);break
            if checks[h]['status'] is None:break
        out[tag]=checks
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=out,coords='Raw0 or raw1 common age zero at panel starts; segment labels reset, no leading/consecutive spaces, at most one marker per age. Consecutive letter alphabets disjoint, all markers excluded from first letters, next marker excluded from current letters. Prefixes use every available cell up to stated horizon. No word-length limit beyond observed horizon, no injectivity/cardinality constraint among letter slots. Exposed corpus.',hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))

