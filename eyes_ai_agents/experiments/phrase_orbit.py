from phrase_letter import *
def case(m,last,d=D):
    links=[];paths=set();ends={}
    for k,w in W.items():
        past=()
        for t in range(24,last+(5 if k=='E2' else 0)+1):
            h=w[t-1];c=d[k][t];b=m[h]=='1'
            if m[h]=='?':raise ValueError((h,t))
            links.append((c,0 if b else h,past,(t-24)%83))
            if b:past=past+((t-24)%83,);paths.add(past)
    order=[()]+sorted(paths)
    r=[' '.join(map(str,[len(order)-1,len(links)]))]
    r+=['%d %d'%(order.index(p[:-1]),p[-1])for p in order[1:]]
    r+=['%d %d %d %d'%(c,h,order.index(p),t)for c,h,p,t in links]
    return '\n'.join(r)
def prefixes(a,last):
    w=[h for k,r in W.items()for h in r[23:last+(5 if k=='E2'else 0)]]
    return sorted({''.join(x if i in w else '?' for i,x in enumerate(m))for m in a})
def setup(a,last):
    w=set(h for k,r in W.items()for h in r[23:last+(5 if k=='E2'else 0)])
    return sorted({''.join(x if i in w else '?' for i,x in enumerate(m))for m in a})
def emit(a,last):
    b=setup(a,last)
    f=Path('tmp/orbit'+str(last)+'.in')
    with f.open('w')as fp:
        print(len(b),file=fp)
        for m in b:print(m,case(m,last),file=fp)
    return b
if __name__=='__main__':
    a=data()
    for last in [31,36,41]:print(last,len(emit(a,last)),flush=True)
