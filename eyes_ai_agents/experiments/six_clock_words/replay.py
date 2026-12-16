from data import HERE,ROOT,load_corpus,clock,spec
from math import gcd
import json,hashlib
def tokens(row,hs,off):
    pool=sorted(set(range(83))-set(hs));state=pool.copy();hold=list(hs);stream=[]
    for t,c in enumerate(row):
        k=state.index(c);stream.append(pool[k]);j=clock[(off+t)%6]
        state[k],hold[j]=hold[j],state[k]
    return stream
def complete(mapping,d,labels):
    active=set(mapping)|set(mapping.values());free=sorted(set(labels)-active)
    seen=set();groups=[]
    for x in sorted(active-set(mapping.values()))+sorted(active):
        if x in seen:continue
        group=[];z=x
        while z not in seen:
            seen.add(z);group.append(z)
            if z not in mapping:break
            z=mapping[z]
        closed=group[-1] in mapping
        n=next(n for n in range(len(group),82) if (n//gcd(n,d)==len(group) if closed else n//gcd(n,d)>=len(group)))
        orbit=[None]*n
        for i,v in enumerate(group):orbit[i*d%n]=v
        for i,v in enumerate(orbit):
            if v is None:orbit[i]=free.pop()
        groups.append(orbit)
    groups.extend([v] for v in free)
    return {x:group[(i+1)%len(group)] for group in groups for i,x in enumerate(group)}
def run():
    result={}
    for begin in (0,1):
        rows=[r[begin:] for r in load_corpus().values()]
        best={r[0]:r for line in (HERE/f'bound{begin}.out').read_text().splitlines() if (r:=list(map(int,line.split())))}
        for k,(_,lost,h0,h1,kept,*phase) in best.items():
            a,i,b,j,n=spec[k];hs=[h0,h1];labels=sorted(set(range(83))-set(hs))
            streams=[tokens(r,hs,p) for r,p in zip(rows,phase)]
            pairs=[(streams[b][j+t-begin],streams[a][i+t-begin]) for t in range(1,n) if kept>>(t-1)&1]
            F=complete(dict(pairs),j-i,labels);assert set(F)==set(F.values())==set(labels)
            perm=[labels.index(F[x]) for x in labels];words=[];active_used=set()
            for row,p in zip(rows,phase):
                deck=labels[:];hold=hs[:];word=[]
                for t,c in enumerate(row):
                    h=deck.index(c);word.append(h);active_used.add(h);z=clock[(t+p)%6]
                    deck[h],hold[z]=hold[z],deck[h];old=deck[:]
                    for u,v in enumerate(perm):deck[v]=old[u]
                words.append(word)
            failures=[t for t in range(1,n) if words[a][i+t-begin]!=words[b][j+t-begin]]
            assert len(failures)==lost
            result[f'{begin}/{k}']=dict(holds=hs,phase=phase,active=labels,perm=perm,words=words,failures=failures,used=len(active_used))
            print(begin,k,failures,len(active_used))
    (HERE/'keys.json').write_text(json.dumps(result))
if __name__=='__main__':run()
