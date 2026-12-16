from flip_cuts import *
from itertools import product
def physical(rows,e,kept):
    seq=segments(e)
    def choices(k,i):
        return [(k,t) for t in range(max([j for a,j in seq if a==k and j<i]+[0]),i)]
    survivors=[];total=tied=0
    for cuts in kept:
        signs=[-1,1 if cuts[0][0]==cuts[1][0] else -1]
        for x,y in product(*(choices(*c) for c in cuts)):
            if x>=y:continue
            total+=1
            if any((a in (x,y))!=(b in (x,y)) for a,b in e.values()):continue
            tied+=1
            if ok(rows,e,cuts,signs,(x,y)):survivors.append((x,y))
    return dict(total=total,tied=tied,survivors=survivors)
if __name__=='__main__':
    d=physical(data,w,run(w,2,data)['kept'])
    print(d['total'],d['tied'],len(d['survivors']),d['survivors'][:10])
