"""Test a common cut plus two fixed swaps against the two minimum late edits."""
from collections import Counter,defaultdict
from itertools import permutations
from pathlib import Path
import hashlib,json
here=Path(__file__).resolve().parent
src=here.parent/'data/corpus.json';catalog=here/'triple_branch_small_swaps.json'
rows=json.loads(src.read_bytes())['full']
tracks=[rows['E4'][57:102],rows['W4'][59:67]+rows['W4'][68:105],rows['E5'][58:103]]
def pairs(h):
    return sorted((a,b) for a,b in h.items() if a<b)
def constraints(hs):
    edges=[];nodes=set()
    def add(x,y,d):
        edges.append((x,y,d%83));nodes.update([x,y])
    for t,col in enumerate(zip(*tracks)):
        ns=[]
        for p,c in enumerate(col):
            if (p,t) in ((0,10),(2,41)):continue
            if (p==0 and t>10) or (p==2 and t>41):c=hs[p].get(c,c)
            ns.append(((p,c),int(p==1 and t>=8)))
        a,off=ns[0]
        for b,off2 in ns[1:]:add(a,b,off-off2)
    return edges
def components(edges):
    # Constraint (a,b,d) means root slot(b) - root slot(a) = d modulo 83.
    g=defaultdict(list)
    for a,b,d in edges:g[a].append((b,d));g[b].append((a,-d))
    values={};pieces=[]
    for root in g:
        if root in values:continue
        values[root]=0;stack=[root];piece={root:0};used={root[0]:{0}}
        while stack:
            x=stack.pop()
            for y,d in g[x]:
                z=(values[x]+d)%83
                if y in values:
                    if values[y]!=z:return None
                else:
                    if z in used.setdefault(y[0],set()):return None
                    used[y[0]].add(z);values[y]=piece[y]=z;stack.append(y)
        pieces.append(piece)
    return pieces
def allmaps(a,b):
    pa,pb=pairs(a),pairs(b)
    for order in permutations(pb):
        for x in (0,1):
            for y in (0,1):
                dest=list(order[0][::1-2*x])+list(order[1][::1-2*y])
                yield list(zip(pa[0]+pa[1],dest))
def run():
    source=json.loads(catalog.read_bytes())['accepted']
    stats=Counter()
    viable=[]
    for r in source:
        h,k=[{int(a):b for a,b in v.items()} for v in r['inverse_east']]
        if len(h)!=len(k):continue
        stats['same_type']+=1
        assert len(h)==4 and r['sol']==[[10,0],[41,2]]
        edges=constraints({0:h,2:k})
        if components(edges) is None:continue
        stats['west_cut']+=1
        for m in allmaps(h,k):
            stats['slot_assignments']+=1
            pieces=components(edges+[((0,a),(2,b),10-41) for a,b in m])
            if pieces is not None:viable.append([h,k,m])
    print(stats,len(viable))
    (here/'triple_binary_cut.json').write_text(json.dumps(dict(counts=stats,placements=viable,
        coords='full raw0 E4[57:102) W4[59:105) E5[58:103), W4[67] inserted A, ordinary A right1 except E4[67], E5[99] B=two disjoint swaps then right1; independent initial decks',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,catalog,Path(__file__))})))
if __name__=='__main__':run()
