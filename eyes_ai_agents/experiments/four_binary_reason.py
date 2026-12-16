from four_binary_clock import *
from collections import defaultdict,deque
def reason(f,ids):
    gr=defaultdict(list)
    for k in ('W1','E2'):
        loc=defaultdict(list)
        for (a,t),h in ids.items():
            if k==a:loc[sum(t>u for a,u in f if a==k),data[k][t]].append((t,h))
        for (seg,c),ls in loc.items():
            for (i,x),(j,y) in product(ls,repeat=2):
                if i!=j:gr[x].append((y,j-i,(k,c,i,j)))
    trig={ids[x] for x in f}
    for x,y in product(trig,repeat=2):
        if x!=y:gr[x].append((y,0,'special'))
    q=deque([(a,0,[]) for a in set(ids.values())-trig]);seen=set()
    while q:
        h,d,path=q.popleft()
        if d%83==1:return path
        if (h,d) in seen or abs(d)>250 or len(path)>=60:continue
        seen.add((h,d))
        for v,w,r in gr[h]:q.append((v,d+w,path+[r]))

