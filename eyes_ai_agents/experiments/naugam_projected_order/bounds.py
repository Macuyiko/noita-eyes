from run import *
from itertools import product
def best(tag,revealed,rev=False,initial=False):
    edges=[tuple(map(int,line.split())) for line in (HERE/(tag+'.in')).read_text().splitlines()[1:]]
    if rev:edges=[(y,x,h) for x,y,h in edges]
    remaining=set(range(len(edges)));parts=[]
    while remaining:
        first=remaining.pop();q=[first];nodes=set(edges[first][:2])
        for i in q:
            for j in sorted(remaining):
                if nodes.intersection(edges[j][:2]):
                    q.append(j);nodes.update(edges[j][:2]);remaining.remove(j)
        parts.append(q)
    dp={(0,0,0):(0,0)}
    for part in parts:
        opts={}
        for bits in product([False,True],repeat=len(part)):
            chosen=[i for i,b in zip(part,bits) if b];A={edges[i][0] for i in chosen};B={edges[i][1] for i in chosen}
            key=len(A),len(A&B),len(B-(A|revealed))
            val=sum(edges[i][2] for i in chosen),sum(1<<i for i in chosen)
            if key not in opts or val<opts[key]:opts[key]=val
        new={}
        for (m,k,r),(c,mask) in dp.items():
            for (dm,dk,dr),(dc,dmask) in opts.items():
                key=m+dm,k+dk,r+dr;val=c+dc,mask|dmask
                if key not in new or val<new[key]:new[key]=val
        dp=new
    optimum=(Fraction(1),0,0,0,0,0)
    for (m,k,r),(v,mask) in dp.items():
        if m<3:continue
        if initial:
            h=m-k
            bound=Fraction(2**v*factorial(m-1)*comb(2*h,h),factorial(2*m-k-1)) if k else Fraction(2**v,factorial(m-1))
        else:bound=Fraction(2**v,factorial(r if r<m else r-1))
        candidate=bound,mask,m,k,r,v
        if candidate<optimum:optimum=candidate
    bound,mask,m,k,r,v=optimum
    selected=[(x,y) for i,(x,y,h) in enumerate(edges) if mask>>i&1]
    return dict(tag=tag,reverse=rev,bound=str(bound),edges=selected,size=m,overlap=k,private=r,visits=v)
def schedule(order,directions):
    used=set();vol=Fraction(1);steps=[]
    for t,rev in zip(order,directions):
        s=best(t,used,rev,initial=not used);steps.append(s);vol*=Fraction(s['bound'])
        used.update(z for e in s['edges'] for z in e)
    return vol,steps
if __name__=='__main__':
    single={k:best(k,set(),initial=True) for k in ['H3','H5','H1']}
    joint={}
    for tags in [('H3','H5'),('H3','H5','H1')]:
        runs=[schedule(order,r) for order in permutations(tags) for r in product([False,True],repeat=len(tags))]
        v,s=min(runs,key=lambda t:t[0]);joint['+'.join(tags)]=dict(bound=str(v),steps=s)
    for k,s in single.items():print(k,s['size'],s['visits'],float(Fraction(s['bound'])))
    for k,s in joint.items():print(k,float(Fraction(s['bound'])),[(t['tag'],t['size'],t['private'],t['visits']) for t in s['steps']])
    (HERE/'bounds.json').write_text(json.dumps(dict(single=single,joint=joint),indent=2))
