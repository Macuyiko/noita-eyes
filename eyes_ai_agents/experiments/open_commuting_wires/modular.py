from integer import *
def modtest(ms,prime,r):
    root,tree,eq=eqs(ms)
    ids={};piv={}
    def pack(x):return {ids.setdefault(t,len(ids)):c%prime for t,c in sorted(x.items()) if c%prime}
    goals=[pack({(k,0,0,0):1}) for k in range(3)]
    def reduce(x):
        while x:
            i=max(x)
            if i not in piv:break
            row=piv[i];scale=-x[i]
            for t,c in row.items():
                d=(x.get(t,0)+scale*c)%prime
                if d:x[t]=d
                else:x.pop(t,None)
        return x
    for delta in sorted(product(range(-r,r+1),repeat=3),key=lambda d:(sum(map(abs,d)),d)):
        for _,e in eq:
            x=reduce(pack(translated(e,delta)))
            if x:
                i=max(x);s=pow(x[i],-1,prime)
                piv[i]={t:c*s%prime for t,c in x.items()}
        if all(not reduce(g.copy()) for g in goals):return True
    return False
if __name__=='__main__':
    m=getmaps()
    for p in [2,3,5,7,11]:print(p,modtest(m,p,2),flush=True)
