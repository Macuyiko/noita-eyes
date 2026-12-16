import itertools


def maps_from(rows,windows):
    maps=[];valid=True
    for a,s,b,t,l in windows:
        m={};inverse={}
        for c,d in zip(rows[a][s:s+l],rows[b][t:t+l]):
            if (c in m and m[c]!=d) or (d in inverse and inverse[d]!=c):valid=False
            m[c]=d;inverse[d]=c
        maps.append(m)
    return maps,valid


def obstructions(rows,maps,normal):
    seeds=set()
    for row in rows:
        last={}
        for j,c in enumerate(row[:-1]):
            if c in last:
                s=frozenset(row[last[c]:j+2])
                if len(s)<=12 and s<=normal:seeds.add(s)
            last[c]=j
    actions=maps+[{b:a for a,b in m.items()} for m in maps]
    closed=set(seeds);queue=list(seeds)
    for s in queue:
        for m in actions:
            if s<=m.keys():
                target=frozenset(m[c] for c in s)
                if target not in closed:closed.add(target);queue.append(target)
    # A smaller forbidden common-intersection set implies all its supersets.
    minimal=[]
    for s in sorted(closed,key=lambda s:(len(s),tuple(sorted(s)))):
        if not any(t<=s for t in minimal):minimal.append(s)
    return [sorted(s) for s in seeds], [sorted(s) for s in closed], [sorted(s) for s in minimal]


def build(rows,windows,n=13,aux=5):
    pairs=list(itertools.combinations(range(n),2));total=len(pairs)+aux;top=0;clauses=[];counters=[]
    def var():
        nonlocal top
        top+=1;return top
    def one(row):
        clauses.append(row[:])
        if len(row)<2:return
        prefix=[var() for _ in row[:-1]]
        counters.extend((v,row[:i+1]) for i,v in enumerate(prefix))
        clauses.append([-row[0],prefix[0]])
        for i in range(1,len(row)-1):clauses.extend([[-row[i],prefix[i]],[-prefix[i-1],prefix[i]],[-row[i],-prefix[i-1]]])
        clauses.append([-row[-1],-prefix[-1]])
    q=[[var() for _ in range(total)] for _ in range(total)]
    bits=[[var() for _ in range(n)] for _ in range(total)]
    normal=[var() for _ in range(total)]
    maps,ok=maps_from(rows,windows)
    g=[[[var() for _ in range(n)] for _ in range(n)] for _ in maps]
    for row in q:one(row)
    for s in range(total):one([q[c][s] for c in range(total)])
    # Canonical auxiliary column names; no chart/card-name anchoring.
    for s in range(len(pairs),total-1):
        for c in range(total):
            for d in range(c+1):clauses.append([-q[c][s],-q[d][s+1]])
    for c in range(total):
        clauses.append([-normal[c]]+q[c][:len(pairs)])
        for s in range(len(pairs)):clauses.append([-q[c][s],normal[c]])
        for x in range(n):
            support=[q[c][s] for s,p in enumerate(pairs) if x in p]
            clauses.append([-bits[c][x]]+support)
            clauses.extend([[-v,bits[c][x]] for v in support])
    forced=set()
    for m,action in zip(maps,g):
        for row in action:one(row)
        for y in range(n):one([action[x][y] for x in range(n)])
        for c,d in m.items():
            if c!=d:forced.update((c,d))
            for x in range(n):
                for y in range(n):clauses.extend([[-action[x][y],-bits[c][x],bits[d][y]],[-action[x][y],bits[c][x],-bits[d][y]]])
    for c in forced:clauses.append([normal[c]])
    # Initial pivot is unknown in the whole-order formulation. The wrapper
    # supplies one common pivot variable; fixing card0 here would invalidate
    # the full card-renaming gauge.
    seeds,closed,minimal=obstructions(rows,maps,forced)
    for s in minimal:
        for x in range(n):clauses.append([-bits[c][x] for c in s])
    if not ok:clauses.append([])
    return dict(n=n,aux=aux,pairs=pairs,top=top,clauses=clauses,q=q,bits=bits,
                normal=normal,g=g,counters=counters,maps=maps,forced=sorted(forced),
                seeds=sorted(seeds),closure=sorted(closed),minimal=sorted(minimal))


def dimacs(m):
    return ('p cnf '+str(m['top'])+' '+str(len(m['clauses']))+'\n'+''.join(' '.join(map(str,c))+' 0\n' for c in m['clauses'])).encode()


def assignment(m,chart,actions):
    values=[False]*(m['top']+1)
    for c,s in enumerate(chart):
        values[m['q'][c][s]]=True;values[m['normal'][c]]=s<len(m['pairs'])
        if s<len(m['pairs']):
            for x in m['pairs'][s]:values[m['bits'][c][x]]=True
    for grid,p in zip(m['g'],actions):
        for x,y in enumerate(p):values[grid[x][y]]=True
    for v,prefix in m['counters']:values[v]=any(values[x] for x in prefix)
    return values
