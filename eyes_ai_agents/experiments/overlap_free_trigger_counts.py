"""Unknown common binary word cancels in aligned reads for commuting row permutations."""
from pathlib import Path
import hashlib
import itertools
import json
import random
from allomorph_commuting_scan import contains

HERE=Path(__file__).resolve().parent
Q=('q',)
def add(a,b):return (a[0]+b[0],a[1]+b[1])
def sub(a,b):return (a[0]-b[0],a[1]-b[1])


class Relations:
    def __init__(self):
        self.edges={}
    def link(self,x,y,d):
        self.edges.setdefault(x,[]).append((y,d))
        self.edges.setdefault(y,[]).append((x,(-d[0],-d[1])))
    def build(self):
        self.pos={};self.orbit={};self.inside={}
        for root in self.edges:
            if root in self.pos:continue
            self.pos[root]=(0,0);self.orbit[root]=root
            stack=[root];rels=set()
            while stack:
                x=stack.pop()
                for y,d in self.edges[x]:
                    v=add(self.pos[x],d)
                    if y not in self.pos:
                        self.pos[y]=v;self.orbit[y]=root;stack.append(y)
                    elif v!=self.pos[y]:rels.add(sub(v,self.pos[y]))
            self.inside[root]=contains(list(rels))
    def equal(self,x,dx,y,dy):
        if x not in self.pos or y not in self.pos or self.orbit[x]!=self.orbit[y]:return False
        return self.inside[self.orbit[x]](sub(add(self.pos[x],dx),add(self.pos[y],dy)))


def phase(i,p,later):
    return (i-8+int(p==1 and i>=8),int(p==0 and i>10)+int(p==2 and i>later)+int(p==1 and i>=8))


def geometry(rows,later,k,h,anchored=True):
    graph=Relations()
    columns=[]
    for i in range(45):
        cells=[(p,rows[p][i+int(p==1 and i>=8)]) for p in range(3)]
        common=[p for p in range(3) if (p,i) not in ((0,10),(2,later))]
        for p,q in itertools.combinations(common,2):
            graph.link(cells[p],cells[q],sub(phase(i,p,later),phase(i,q,later)))
        columns.append([(cells[p],phase(i,p,later)) for p in common])
    if anchored:
        graph.link((1,rows[1][8]),Q,(0,0))
        graph.link((0,rows[0][10]),Q,(2,k))
        graph.link((2,rows[2][later]),Q,(later-8,k+h))
    graph.build()
    return graph,columns


def analyze(rows,later,k,h,anchored=True):
    graph,columns=geometry(rows,later,k,h,anchored)
    for x,y in itertools.combinations(graph.pos,2):
        if x[0]==y[0] and graph.equal(x,(0,0),y,(0,0)):
            return 'root collision'
    if not anchored:return 'open'
    # T=A, R=B/A. A position known to be Q must use the trigger,
    # and a position known to be B(Q) cannot be read at all.
    # An ordinary head whose A-image is Q cannot be ordinary either.
    def usable(i,ctcount,bit):
        x,d=columns[i][0]
        v=add(d,(0,ctcount))
        if graph.equal(x,v,Q,(1,1)):return False
        if not bit:return not (graph.equal(x,v,Q,(0,0)) or graph.equal(x,add(v,(1,0)),Q,(0,0)))
        # If the read is Q, any forced mismatch via distinct labels in this
        # root rules it out. A declared trigger also cannot be its own reserve.
        if graph.equal(x,add(v,(1,1)),Q,(0,0)):return False
        return True
    # Count before column 8 is the arbitrary gauge. Permit any initial count
    # from -8..0, then require exactly the chosen landmark counts.
    counts=set(range(-8,1))
    for i in range(45):
        if i in (8,10,later):
            counts&={{8:0,10:k,later:k+h}[i]}
        counts={c+b for c in counts for b in ((0,) if i in (10,later) else (0,1)) if usable(i,c,b)}
        if not counts:return 'guard/count'
    return 'open'


def plant(seed,later):
    rng=random.Random(seed)
    q=0
    ordinary=[(2*i) for i in range(1,11)]
    template=rng.choices([q]+ordinary,k=45)
    template[10]=rng.choice(ordinary);template[later]=rng.choice(ordinary)
    rows=[];roots=[]
    for p in range(3):
        w=template.copy()
        if p==0:w[10]=q
        if p==2:w[later]=q
        if p==1:w.insert(8,q)
        root=rng.sample(range(83),83);roots.append(root);s=0;row=[]
        for x in w:
            row.append(root[(x-s)%83])
            s+=3 if x==q else 1
        rows.append(row)
    k=template[8:10].count(q);h=template[10:later].count(q)
    assert analyze(rows,later,k,h)=='open'
    return hashlib.sha256(json.dumps([roots,template]).encode()).hexdigest()


def main():
    src=HERE.parent/'data/corpus.json'
    data=json.loads(src.read_bytes())['full']
    assert sum(map(len,data.values()))==1036
    rows=[data[n][a:b] for n,a,b in [('E4',57,102),('W4',59,105),('E5',58,103)]]
    controls=[plant(seed,later) for seed in range(1610,1626) for later in (39,41)]
    out={}
    for later in (39,41):
        assert analyze(rows,later,0,0,False)=='open'
        result=[(k,h,analyze(rows,later,k,h)) for k in range(3) for h in range(later-10)]
        print(later,{s:sum(r[2]==s for r in result) for _,_,s in result})
        out[later]=result
    paths=(src,Path(__file__),HERE/'allomorph_commuting_scan.py')
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=out,plantHashes=controls,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})))

if __name__=='__main__':main()
