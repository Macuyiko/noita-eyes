"""Minimum single-panel substitutions when an edited track may change its relative relabeling."""
import itertools,json,hashlib
from pathlib import Path
from collections import Counter
here=Path(__file__).resolve().parent
src=here.parent/'data/corpus.json'
rows=json.loads(src.read_bytes())['full']
starts={'E4':68,'W4':71,'E5':69}
def compatibility(tracks,edits,insert=None):
    parent={}
    def root(a):
        parent.setdefault(a,a)
        while parent[a]!=a:
            parent[a]=parent[parent[a]]
            a=parent[a]
        return a
    epoch=[0]*3
    for j,col in enumerate(zip(*tracks)):
        if insert is not None and j==insert[0]:epoch[insert[1]]+=1
        nodes=[(i,epoch[i],c) for i,c in enumerate(col)]
        common=[node for i,node in enumerate(nodes) if (j,i) not in edits]
        for node in common[1:]:
            parent[root(node)]=root(common[0])
        for i in range(3):
            # Edited output can be unconstrained relative to the other branches.
            if (j,i) in edits:epoch[i]+=1
    parts={}
    for a in list(parent):
        chart=a[:2]
        x=root(a)
        if x in parts.setdefault(chart,set()):return False
        parts[chart].add(x)
    # A proper coloring extends partial injective charts to full permutations.
    import networkx as nx
    g=nx.Graph()
    for vs in parts.values():
        g.add_nodes_from(vs)
        g.add_edges_from(itertools.combinations(vs,2))
    colors=nx.coloring.greedy_color(g,strategy='saturation_largest_first')
    assert len(set(colors.values()))<=83
    return True

def search(tracks,cap=5,insert=None):
    n=len(tracks[0])
    conflicts=[]
    for a,b in itertools.combinations(range(3),2):
        for j in range(n):
            for h in range(j):
                if insert is not None and insert[1] in (a,b) and h<insert[0]<=j:continue
                if (tracks[a][j]==tracks[a][h])!=(tracks[b][j]==tracks[b][h]):
                    conflicts.append(frozenset((t,i) for t in range(h,j+1) for i in (a,b)))
    conflicts.sort(key=len)
    for k in range(cap+1):
        seen=set();solutions=[]
        def test(edits):
            if edits in seen:return
            seen.add(edits)
            missing=next((q for q in conflicts if edits.isdisjoint(q)),None)
            if missing is None and compatibility(tracks,edits,insert):
                solutions.append(sorted(edits))
                return
            if len(edits)==k:return
            opts=missing if missing is not None else itertools.product(range(n),range(3))
            for e in opts:
                if e not in edits:test(edits|{e})
        test(frozenset())
        if solutions:return dict(minimum=k,solutions=solutions,visited=len(seen))
    return dict(minimum=None)
def run():
    plant=[[0,1,0,1,0,1],[10,11,10,11,10,11],[20,21,22,24,23,24]]
    positive=search(plant)
    assert positive['minimum']==1 and [(2,2)] in positive['solutions']
    res=[]
    for lo,hi in [(-1,31),(-3,34),(-11,34)]:
        tracks=[rows[name][start+lo:start+hi] for name,start in starts.items()]
        rec=search(tracks)
        res.append(dict(lo=lo,hi=hi,**rec))
        print(lo,hi,rec['minimum'],len(rec.get('solutions',[])),Counter(tuple(sorted(i for t,i in s)) for s in rec.get('solutions',[])),flush=True)
    (here/'triple_branch_edits.json').write_text(json.dumps(dict(results=res,coords='raw0; range from E4 68 W4 71 E5 69. Solution times relative to range start; panel IDs 0,1,2 respectively',
        plant=positive,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,Path(__file__))})))
if __name__=='__main__':run()

