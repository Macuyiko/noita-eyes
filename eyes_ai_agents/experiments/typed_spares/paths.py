from subsets import *
sys.path.insert(0,str(HERE.parent/'stationary_spare_width'))
from ties import components
def active(row,small,hs):
    pool=sorted(set(range(83))-set(hs));deck=pool[:];held=hs[:];out=[]
    for c in row:
        j=int(c in small);h=deck.index(c);out.append(pool[h]);deck[h],held[j]=held[j],deck[h]
    return out
def test(raw,begin,gs):
    rows=[r[begin:] for r in raw];choices=surviving(rows,gs);out=[]
    for bank,(small,large) in choices:
        cnt=[0]*8;B=set(bank)
        for a,b in itertools.product(large,small):
            W=[active(r,B,[a,b]) for r in rows]
            for mask in range(1,8):
                E=[]
                for m,(i,s,j,t,n) in enumerate(spec):
                    if mask>>m&1:E.extend((W[j][t+k-begin],W[i][s+k-begin],t-s) for k in range(1,n))
                if all(all(g[2] for g in components([e for e in E if (e[0] in B)==side],size-1)) for side,size in [(True,len(bank)),(False,83-len(bank))]):cnt[mask]+=1
        out.append((bank,len(small)*len(large),cnt))
    return out
if __name__=='__main__':
    raw=list(load_corpus().values());print(test(raw,1,groups(raw,7,1)))
