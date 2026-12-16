from omissions import *
def find_banks(rows,groups):
    ids={c:i+1 for i,g in enumerate(groups) for c in g};major=max(groups,key=len)
    clauses={(-ids[major[0]],),tuple(range(1,len(groups)+1))}
    for row in rows:
        prev={}
        for t,c in enumerate(row):
            if c in prev:
                x=ids[c];others={ids[w] for w in row[prev[c]+1:t]}
                if x not in others:
                    clauses.add(tuple(sorted({-x}|others)));clauses.add(tuple(sorted({x}|{-y for y in others})))
            prev[c]=t
    def dfs(fn,used):
        if () in fn:return
        if len(used)==len(groups):
            bank={c for c,k in ids.items() if k in used}
            avail=[set(range(83))-bank,bank.copy()]
            for row in rows:
                for j in (0,1):
                    c=next((c for c in row if (c in bank)==j),None);avail[j].discard(c)
            if all(avail):yield tuple(sorted(bank)),tuple(sorted(avail[0])),tuple(sorted(avail[1]))
            return
        unit=next((c[0] for c in fn if len(c)==1),0)
        v=abs(unit) if unit else next(k for k in range(1,len(groups)+1) if k not in used and -k not in used)
        for z in ([unit] if unit else [v,-v]):
            yield from dfs({tuple(i for i in c if i!=-z) for c in fn if z not in c},used|{z})
    return list(dfs(clauses,set()))
def positions(row,bank,hold):
    pos={x:x for x in range(83) if x not in hold};hold=list(hold);seq=[]
    for c in row:
        token=pos.pop(c);j=int(c in bank);pos[hold[j]]=token;hold[j]=c;seq.append(token)
    return seq
def contradiction(E,n):
    adj={}
    for x,y,d in E:
        adj.setdefault(x,[]).append((y,d));adj.setdefault(y,[]).append((x,-d))
    # For each orbit length, embed from a chosen origin and check every edge.
    seen=set()
    for s in adj:
        if s in seen:continue
        todo=[s];seen.add(s)
        for x in todo:
            for y,d in adj[x]:
                if y not in seen:seen.add(y);todo.append(y)
        for L in range(len(todo),n+1):
            pos={s:0};ok=True
            for x in todo:
                for y,d in adj[x]:
                    a=(pos[x]+d)%L
                    if pos.setdefault(y,a)!=a:ok=False;break
                if not ok:break
            if ok and len(set(pos.values()))==len(todo):break
        else:return True
    return False
def verify():
    raw=list(load_corpus().values());saved=json.loads((HERE/'omissions.json').read_text())
    for begin in (0,1):
        rows=[r[begin:] for r in raw]
        @lru_cache(None)
        def reach(gs):return find_banks(rows,gs)
        @lru_cache(None)
        def ed(bank,h0,h1):
            W=[positions(row,set(bank),(h0,h1)) for row in rows]
            return [(W[j][t+k-begin],W[i][s+k-begin],t-s,m,k) for m,(i,s,j,t,n) in enumerate(spec) for k in range(1,n)]
        @lru_cache(None)
        def bad(e,n):return contradiction(e,n)
        for rep in saved[str(begin)]:
            omit=tuple(rep['omit'] or []);gs=tuple(map(tuple,filtered(raw,omit)))
            choices=reach(gs)
            assert {b for b,a,h in choices}==set(map(tuple,rep['banks']))
            checked=0
            for bank,large,small in choices:
                for h0,h1 in itertools.product(large,small):
                    E=ed(bank,h0,h1);checked+=1
                    assert any(bad(tuple(sorted({(x,y,d) for x,y,d,m,k in E if (m,k)!=omit and (x in bank)==side})),cap)
                               for side,cap in [(False,82-len(bank)),(True,len(bank)-1)])
            assert checked==rep['keys'] and rep['passed']==0
if __name__=='__main__':verify()
