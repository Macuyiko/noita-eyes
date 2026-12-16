"""Check counts against prefix times and reconstruct consistent modular potentials."""
from collections import Counter,defaultdict
from prepare import *
def replay(rows,specs,res):
    hits=defaultdict(Counter)
    for a,i,j,x,n in res['hits']:
        assert 0<n<=len(set(rows[a][i:j])-{x})+rows[a][i:j].count(x)
        hits[a,i,j][x]=n
    schedule=[]
    for (a,i,j),counts in hits.items():
        assigned={};tasks=[x for x,n in counts.items() for _ in range(n)]
        def place(t,seen):
            for z in range(i,j):
                if z in seen or rows[a][z]==tasks[t]:continue
                seen.add(z)
                if z not in assigned or place(assigned[z],seen):
                    assigned[z]=t;return True
            return False
        for t in range(len(tasks)):
            assert place(t,set())
        schedule.extend((a,z,tasks[t]) for z,t in sorted(assigned.items()))
    assert len({(a,t) for a,t,x in schedule})==len(schedule)
    # Recover unconstrained root coordinates by graph traversal. Positions may coincide.
    adj=defaultdict(list);s=res['sigma']
    for a,i,b,j,l in specs:
        for x,y in set(zip(rows[a][i:i+l],rows[b][j:j+l])):
            left=sum(aa==a and t<i and xx==x for aa,t,xx in schedule)
            right=sum(aa==b and t<j and xx==y for aa,t,xx in schedule)
            d=(i-j)*s+rows[a][:i].count(x)-rows[b][:j].count(y)-left+right
            adj[x].append((y,d));adj[y].append((x,-d))
    slots={}
    for x in adj:
        if x in slots:continue
        slots[x]=0;q=[x]
        for v in q:
            for w,d in adj[v]:
                value=(slots[v]+d)%83
                if w not in slots:slots[w]=value;q.append(w)
                assert slots[w]==value
    return schedule
def main():
    rows=list(load_corpus().values());data=json.loads((HERE/'timed.json').read_text())
    schedules={}
    for n,k in [('pair',2),('three',3)]:
        schedules[n]=[replay(rows,spec[:k],r) for r in data[n]]
        assert len(schedules[n])==83
    (HERE/'schedules.json').write_text(json.dumps(schedules))
if __name__=='__main__':main()
