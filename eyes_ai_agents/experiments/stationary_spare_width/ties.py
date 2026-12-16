from check import HERE,load_corpus,tokens
from collections import defaultdict,Counter
from itertools import combinations
from math import gcd
import json
spec=[('H3','E4',68,'W4',71,34),('H5','W1',29,'E2',34,28),('H1','E2',39,'E2',74,32)]
def components(edges,n):
    adj=defaultdict(list)
    for x,y,d in edges:
        adj[x].append((y,d));adj[y].append((x,-d))
    seen=set();out=[]
    for start in adj:
        if start in seen:continue
        phase={start:0};queue=[start];g=0
        for x in queue:
            for y,d in adj[x]:
                v=phase[x]+d
                if y not in phase:phase[y]=v;queue.append(y)
                else:g=gcd(g,v-phase[y])
        seen.update(phase)
        sizes=[k for k in range(len(phase),n+1) if g%k==0 and len({v%k for v in phase.values()})==len(phase)]
        out.append((len(phase),g,sizes))
    return out
def run():
    allrows=load_corpus();report={}
    for begin in (0,1):
        rows={k:v[begin:] for k,v in allrows.items()}
        for trim in (0,1):
            for size in (1,2,3):
                for chosen in combinations(spec,size):
                    name=' '.join(p[0] for p in chosen)
                    good=[];entries=[]
                    for h in range(83):
                        data=tokens(rows,h,83)
                        if data['status']!='TOKENS':continue
                        words=data['rows'];eq=[]
                        for _,a,i,b,j,n in chosen:
                            eq.extend((words[b][j+t-begin],words[a][i+t-begin],j-i) for t in range(trim,n))
                        parts=components(eq,82)
                        if all(q[2] for q in parts):good.append(h)
                        entries.append([h,parts])
                    report[f'{begin}/{trim}/{name}']=good
                    print(begin,trim,name,len(good))
    (HERE/'ties.json').write_text(json.dumps(report))
if __name__=='__main__':run()
