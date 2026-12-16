from universal import *
def addscaled(x,y,k):
    for t,v in y.items():
        c=x.get(t,0)+k*v
        if c:x[t]=c
        else:x.pop(t,None)
    return x
def translated(x,d):
    return {(g,i+d[0],j+d[1],k+d[2]):c for (g,i,j,k),c in x.items()}
def edgepoly(x,k,back):
    t={(k,0,0,0):1}
    if back:return translated(addscaled(dict(x),t,-1),displacement(k,-1))
    return addscaled(translated(x,displacement(k,1)),t,1)
def eqs(ms):
    nodes,tree,_=graph(ms)[0]
    labels={nodes[0]:{}}
    for a,k,b in tree:labels[b]=edgepoly(labels[a],k//2,k%2)
    eq=[]
    for k,m in enumerate(ms):
        for a,b in m:
            if a in labels:
                e=addscaled(edgepoly(labels[a],k,False),labels[b],-1)
                if e:eq.append(((a,k,b),e))
    return nodes[0],tree,eq
def integer_proof(ms,r):
    root,tree,eq=eqs(ms)
    ids={};piv={};ops=[]
    def coded(p):return {ids.setdefault(t,len(ids)):c for t,c in sorted(p.items())}
    goals=[coded({(k,0,0,0):1}) for k in range(3)]
    def reduce(x,w):
        while x:
            i=max(x)
            if i not in piv:break
            row,proof=piv[i]
            k=-x[i]*row[i]
            addscaled(x,row,k);addscaled(w,proof,k)
        return x,w
    for delta in sorted(product(range(-r,r+1),repeat=3),key=lambda d:(sum(map(abs,d)),d)):
        for edge,e in eq:
            index=len(ops);ops.append((edge,delta))
            x,w=reduce(coded(translated(e,delta)),{index:1})
            if x and abs(x[max(x)])==1:piv[max(x)]=(x,w)
        results=[reduce(g.copy(),{}) for g in goals]
        if all(not x for x,w in results):break
    return dict(root=root,tree=tree,probes=len(ops),certificates=[
        [[*ops[i],-c] for i,c in sorted(w.items())] if not x else None for x,w in results])
if __name__=='__main__':
    m=getmaps()
    for rad in [1,2,3]:
        p=integer_proof(m,rad)
        print(rad,[len(w or []) for w in p['certificates']],flush=True)
        if all(p['certificates']):
            (HERE/'integer.json').write_text(json.dumps(p));break
