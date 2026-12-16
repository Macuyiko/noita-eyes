from step_three import *
Q=Path(__file__)
cycle=[40,21,26,67,40]
cells=[]
for x,y in zip(cycle,cycle[1:]):
    choices=[]
    for u,v in eq:
        if D[u[0]][u[1]]==y:u,v=v,u
        if D[u[0]][u[1]]==x and D[v[0]][v[1]]==y:choices.append((u,v))
    cells.append(sorted(choices))
def compose(g,h):
    out=[]
    for bitset in g:
        z=0
        while bitset:
            lo=bitset&-bitset;z|=h[lo.bit_length()-1];bitset-=lo
        out.append(z)
    return out
def one(d,sign,start):
    a,b=layout(d,sign)
    forw=[(1<<x)|(1<<y) for x,y in zip(a,b)]
    back=[(1<<a.index(x))|(1<<b.index(x)) for x in range(83)]
    diag=[1<<x for x in range(83)]
    F=[diag];G=[diag]
    for _ in range(104):
        F.append(compose(F[-1],forw));G.append(compose(G[-1],back))
    # For each of four card links, require all repeated copies to agree on roots.
    R=diag;single=diag;last=diag
    for group in cells:
        options=[compose(F[u[1]-start],G[v[1]-start]) for u,v in group]
        single=compose(single,options[0]);last=compose(last,options[-1])
        inter=options[0]
        for q in options[1:]:inter=[x&y for x,y in zip(inter,q)]
        R=compose(R,inter)
    return [sum(bool(x&y) for x,y in zip(diag,r)) for r in [single,last,R]]
if __name__=='__main__':
    rec=[(d,s,t,*one(d,s,t)) for d,s,t in product(range(1,42),[-1,1],[0,1])]
    print([sum(not row[i] for row in rec)for i in [3,4,5]],[(d,s,t) for d,s,t,x,y,z in rec if not z and (d in [4,7,9,41])])
    files=[Z,B,Q,source,Q.with_name('fresh_clock.py')]
    Q.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in files},coordinates='all nine raw0 or raw1 full. d,sign,start,first,last,all diagonal counts',cells=cells,results=rec))+'\n')
