from branch_min import *
import random
from collections import defaultdict
file=Path(__file__)
def search(n):
    rng=random.Random(2242)
    panels=['E1','W1','E2']
    times=defaultdict(set)
    for k in D:
        for i,c in enumerate(D[k][:n if k in panels else 1]):
            times[c].add(i)
    for rep in range(30000):
        g=[2]*28+[3]*9;rng.shuffle(g)
        H=set(itertools.accumulate(g[:-1],initial=0))
        A=H-{0}
        def good(x,t):return (x+t)%83 in A
        mask=sum(1<<x for x in A)
        shifted=[((mask | mask<<83)>>i)&((1<<82)-1)for i in range(n)]
        poss={}
        for c,ts in sorted(times.items(),key=lambda z:-len(z[1])):
            if c in (52,66):continue
            bits=(1<<82)-1
            for t in ts:bits &= shifted[t]
            if not bits:break
            poss[c]=[x for x in range(82)if bits>>x&1]
        else:
            pass
        if not bits:continue
        for swap in ['E2','W1']:
            pos=27 if swap=='E2' else 28
            if pos-1 not in H:continue
            def rec(j,m):
                if j<3:
                    k=panels[j];c=D[k][0]
                    for x in poss[c]:
                        if x in m.values() or not good(x,11) or (k=='E2' and n>30 and not good(x,29)):continue
                        if k==swap and not good(x,54-pos):continue
                        ans=rec(j+1,{**m,c:x})
                        if ans:return ans
                    return
                used=set(m.values())|{82}|{x-1 for x in m.values()}
                match={}
                def find(c,seen):
                    for x in poss[c]:
                        if x in used or x in seen:continue
                        seen.add(x)
                        if x not in match or find(match[x],seen):
                            match[x]=c;return True
                    return False
                if not all(find(c,set())for c in sorted(poss,key=lambda c:len(poss[c]))if c not in m):return
                match.update({x:c for c,x in m.items()});match[82]=66;match[m[D[swap][0]]-1]=52
                it=iter(sorted(set(range(83))-set(match.values())))
                return [match[i] if i in match else next(it)for i in range(83)]
            a=rec(0,{})
            if a:
                return dict(n=n,rep=rep,H=sorted(H),deck=a)
if __name__=='__main__':
    for n in (50,40,33):
        a=search(n);print(n,a,flush=True)
        if a:
            file.with_name('lag_reunion_key.json').write_text(json.dumps(a));break
