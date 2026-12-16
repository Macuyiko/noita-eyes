import itertools

def triples(n):return list(itertools.combinations(range(n),3))
def build(n,labels,maps,last):
    ts=triples(n);top=0;clauses=[];one_counters=[];two_counters=[]
    def fresh(k=1):
        nonlocal top
        vs=list(range(top+1,top+k+1));top+=k;return vs
    def one(vs):
        clauses.append(vs[:])
        if len(vs)<2:return
        ps=fresh(len(vs)-1)
        for i,z in enumerate(ps):one_counters.append([z,vs[:i+1]])
        clauses.append([-vs[0],ps[0]])
        for i in range(1,len(vs)-1):clauses.extend([[-vs[i],ps[i]],[-ps[i-1],ps[i]],[-vs[i],-ps[i-1]]])
        clauses.append([-vs[-1],-ps[-1]])
    q={c:fresh(len(ts)) for c in labels};members={c:fresh(n) for c in labels}
    for row in q.values():one(row)
    false=fresh()[0];clauses.append([-false])
    for t in range(len(ts)):
        u=v=false
        for c in labels:
            x=q[c][t];uu,vv=fresh(2)
            clauses.extend([[-u,uu],[-x,uu],[-uu,u,x],[-v,vv],[-u,-x,vv],[-vv,v,u],[-vv,v,x],[-v,-x]])
            two_counters.append([uu,vv,u,v,x]);u,v=uu,vv
    for c in labels:
        for v in range(n):
            support=[q[c][t] for t,T in enumerate(ts) if v in T]
            clauses.append([-members[c][v]]+support)
            clauses.extend([[-z,members[c][v]] for z in support])
    matrices=[]
    for _ in maps[:-1]:
        g=[fresh(n) for _ in range(n)];matrices.append(g)
        for row in g:one(row)
        for row in zip(*g):one(list(row))
    for j,m in enumerate(maps):
        for c,d in m.items():
            if j==len(maps)-1:
                for v in range(n):clauses.extend([[-members[c][v],members[d][last[v]]],[members[c][v],-members[d][last[v]]]])
            else:
                for v in range(n):
                    for w in range(n):clauses.extend([[-matrices[j][v][w],-members[c][v],members[d][w]],[-matrices[j][v][w],members[c][v],-members[d][w]]])
    return dict(n=n,labels=labels,maps=maps,last=last,triples=ts,top=top,clauses=clauses,q=q,members=members,
                matrices=matrices,false=false,one_counters=one_counters,two_counters=two_counters)

def assignment(m,chart,ps):
    values=[False]*(m['top']+1)
    for c,t in chart.items():
        i=m['triples'].index(tuple(t));values[m['q'][c][i]]=True
        for v in t:values[m['members'][c][v]]=True
    for j,p in enumerate(ps[:-1]):
        for a,b in enumerate(p):values[m['matrices'][j][a][b]]=True
    for z,prefix in m['one_counters']:values[z]=any(values[x] for x in prefix)
    for uu,vv,u,v,x in m['two_counters']:
        values[uu]=values[u] or values[x];values[vv]=values[v] or (values[u] and values[x])
    return values

def dimacs(m):
    return ('p cnf '+str(m['top'])+' '+str(len(m['clauses']))+'\n'+''.join(' '.join(map(str,c))+' 0\n' for c in m['clauses'])).encode()
