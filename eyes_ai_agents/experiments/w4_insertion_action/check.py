from pathlib import Path
from itertools import product
from collections import Counter
import sys,json,hashlib
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from eyes import load_corpus

def mapping(edges):
    d={};inv={}
    for a,b in edges:
        if d.setdefault(a,b)!=b or inv.setdefault(b,a)!=a:return None
    return d

def arrows(before,after):
    a,b=mapping(before),mapping(after)
    assert a is not None and b is not None
    return {a[x]:b[x] for x in a.keys()&b}

def chains(G):
    nodes=set(G)|set(G.values())
    result=[]
    for r in sorted(set(G)-set(G.values())):
        chain=[r]
        while chain[-1] in G:
            chain.append(G[chain[-1]])
        result.append(chain)
    return result,nodes

def cycles(P):
    seen=set();sizes=[]
    for x in range(len(P)):
        if x in seen:continue
        y=x;size=0
        while y not in seen:
            seen.add(y);size+=1;y=P[y]
        assert y==x;sizes.append(size)
    return sizes

def can_fit(parts,capacity):
    if len(parts)==0:return True
    n,*tail=parts
    used=set()
    for i,k in enumerate(capacity):
        if k<n or k in used:continue
        used.add(k)
        nxt=capacity[:];nxt[i]-=n
        if can_fit(tail,nxt):return True
    return False

def run():
    c=load_corpus();W=c['W4']
    before=list(zip(c['E5'][33:66],W[34:67]))
    after=list(zip(c['E5'][66:99],W[68:101]))
    T=arrows(before,after)
    paths,used=chains(T)
    assert W[67]==21 and len(T)==9 and len(used)==17 and len(paths)==8 and 21 not in used
    parts=sorted(map(len,paths),reverse=True)
    assert parts==[3]+[2]*7
    # Close every required path into its own cycle, attaining both bounds.
    completion=dict(enumerate(range(83)))
    for path in paths:
        for a,b in zip(path,path[1:]+path[:1]):completion[a]=b
    row=list(completion.values())
    assert sorted(row)==list(range(83)) and all(completion[x]==y for x,y in T.items())
    assert sum(x!=y for x,y in completion.items())==17 and 83-len(cycles(row))==9
    omission={}
    for block in (0,1):
        for index in range(len(before if block==0 else after)):
            edited=before[:index]+before[index+1:] if block==0 else after[:index]+after[index+1:]
            U=arrows(edited,after) if block==0 else arrows(before,edited)
            _,moved=chains(U);omission[f'{block}/{index}']=[len(U),len(moved)]
    e4_before=list(zip(c['E4'][46:65],W[48:67]))
    e4_after=list(zip(c['E4'][68:98],W[71:101]))
    e4_gap=list(zip(c['E4'][65:68],W[68:71]))
    invalid=[i for i,pair in enumerate(e4_gap) if mapping(e4_after+[pair]) is None]
    assert invalid==[1,2]
    profile=[]
    jobs=ROOT/'experiments/r3_local_schedule/eyes.jobs'
    for l in jobs.read_text().splitlines():
        i,s,k,*P=map(int,l.split());lens=cycles(P)
        # The inserted trigger card is at slot zero and is outside all
        # nine observed action edges. Reserve one position from its cycle.
        seen={0};q=P[0]
        while q:seen.add(q);q=P[q]
        lens[lens.index(len(seen))]-=1
        profile.append([i,s,k,can_fit(parts,sorted(lens,reverse=True))])
    files=[Path(__file__),ROOT/'data/corpus.json',jobs]
    result=dict(paths=paths,permutation=row,omission=omission,secondary_gap_conflicts=invalid,profiles=profile,
        coordinates='zero-based header-inclusive half-open',hashes={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
    (HERE/'result.json').write_text(json.dumps(result,indent=2))
    print(paths, min(x[0] for x in omission.values()),min(x[1] for x in omission.values()),Counter((r[0],r[-1]) for r in profile))
if __name__=='__main__':run()
