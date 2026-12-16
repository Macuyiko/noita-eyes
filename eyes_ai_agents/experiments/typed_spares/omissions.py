from drop import *
from functools import lru_cache
def solve(raw,begin):
    rows=[r[begin:] for r in raw];G=gaps(rows)
    @lru_cache(None)
    def banks(signature):
        gs=[list(g) for g in signature]
        return surviving(rows,gs)
    @lru_cache(None)
    def bankedges(bank,h0,h1):
        S=set(bank);words=[active(r,S,[h0,h1]) for r in rows]
        return [(words[j][t+k-begin],words[i][s+k-begin],t-s,m,k) for m,(i,s,j,t,n) in enumerate(spec) for k in range(1,n)]
    @lru_cache(None)
    def acceptable(eq,size):
        return all(g[2] for g in components(eq,size))
    result=[]
    omits=[None]+[(m,k) for m,(_,i,_,j,n) in enumerate(spec) for k in range(1,n)]
    for omit in omits:
        gs=filtered(raw,omit);choices=banks(tuple(map(tuple,gs)))
        disjoint=[(a,b) for (a,_),(b,_) in itertools.combinations(choices,2) if set(a).isdisjoint(b)]
        keys=0;passed=0
        for bank,(small,large) in choices:
            S=set(bank)
            for a,b in itertools.product(large,small):
                keys+=1
                E=bankedges(tuple(bank),a,b)
                eq=[(x,y,d) for x,y,d,m,k in E if (m,k)!=omit]
                supported=True
                for side,n in [(False,82-len(bank)),(True,len(bank)-1)]:
                    z=tuple(sorted(set(e for e in eq if (e[0] in S)==side)))
                    if any((x in S)!=(y in S) for x,y,d in z) or not acceptable(z,n):supported=False;break
                passed+=supported
        result.append(dict(omit=omit,banks=[x for x,h in choices],disjoint=disjoint,keys=keys,passed=passed))
    print(begin,'pre-shuffle at full/one-drop',result[0]['keys'],sum(r['keys']>0 for r in result[1:]),'disjoint',sum(bool(r['disjoint']) for r in result),'survive',sum(r['passed'] for r in result))
    return result
if __name__=='__main__':
    raw=list(load_corpus().values())
    (HERE/'omissions.json').write_text(json.dumps({b:solve(raw,b) for b in (0,1)}))
