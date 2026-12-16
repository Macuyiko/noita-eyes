from branch_min import *
events[2]=('W4',7,'W2')
oldbuild=build
def build(d):
    lines=oldbuild(d).decode().splitlines()
    v=lines[1].split()
    lines[1]=' '.join([str(int(v[0])+1)]+v[1:]+[str(d['W2'][6]),'6','1'])
    return ('\n'.join(lines)+'\n').encode()
def domains(src):
    n,_,*v=map(int,Path(src).read_text().split());H=v[:83];cut=v[83:]
    def pos(j,t):return (j+t)%n if j<n else n+(j-n+t)%(83-n)
    def h(j,t):return H[pos(j,t)]
    A=[pos(i,1)for i in range(83)]
    dom=[[set(range(83))for c in range(83)]for k in range(18)]
    edges=[(names.index(k),j,t+1)for j,(k,t,l) in enumerate(events[1:],1)]+[(k,k+9,t+1)for k,t in enumerate(cut)]
    for k,row in enumerate(build(D).decode().splitlines()[1:]):
        r=list(map(int,row.split()[1:]))
        for c,t,b in zip(r[::3],r[1::3],r[2::3]):dom[k+9*(t>cut[k])][c]&={i for i in range(83)if h(i,t)==bool(b)}
    print('empty',[(k,c)for k,r in enumerate(dom)for c,v in enumerate(r)if not v])
    for j,k,t in [*reversed(edges),*edges]:
        u={i for i in range(83)if h(i,t)==0}
        for c in range(83):
            a=dom[j][c];b=dom[k][c];s=a&b|(u if a&u and b&u else set())
            if not s and a and b:print('conflict',j,k,c,t,a,b)
            a&=s;b&=s
    return A,H,cut,dom,edges,pos
