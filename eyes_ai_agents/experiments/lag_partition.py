from lag_native import *
file=Path(__file__)
def check(stage):
    s=Solver(name='cadical195');pool=IDPool();add=s.add_clause
    def one():
        a=[pool.id() for i in range(83)]
        add(a)
        for cl in CardEnc.atmost(a,1,vpool=pool,encoding=1).clauses:add(cl)
        return a
    H=[pool.id() for i in range(83)]
    add([H[0]])
    for i in range(83):add([-H[i],-H[i-1]])
    P={};E={};states={};heads={}
    for k,n in [('W1',7),('W2',12),('W3',11),('E3',12)]:
        P[k]={};r=D[k]
        for t in range(1,n+1):
            a=tuple(r[1:t]);b=a+(r[t],)
            if a not in states:
                states[a]={c:one()for c in [26,29,60,74,46]}
                for i in range(83):
                    for c,d in itertools.combinations(states[a],2):add([-states[a][c][i],-states[a][d][i]])
            if b not in heads:
                p=heads[b]=one();e=E[p[0]]=pool.id()
                add([-e,p[0]])
                if t==1:add([-e])
                for i,x in enumerate(p):add([-x,H[i]])
            p=P[k][t]=heads[b];e=E[p[0]]
            for c,x in states[a].items():
                for i,z in enumerate(x):
                    add([-z,p[i] if r[t]==c else -p[i]])
                if t==n:continue
                if b not in states:states[b]={d:one()for d in states[a]}
                y=states[b][c]
                for i,z in enumerate(x):
                    u=y[(i+1)%83]
                    add([e,-z,u])
                    if t==1:continue
                    v=P[k][t-1][i]
                    add([-e,-x[0],-v,u])
                    if i:
                        add([-e,-z,v,u])
                        add([-e,-z,-v,y[1]])
    add([H[2]])
    add([P['W2'][6][64]])
    def miss(k,t,h):
        j=t-h;c=D[k][t]
        return [-P[k][t][h],-E[P[k][j][0]],-states[tuple(D[k][1:j+1])][c][1]]
    if stage==0:
        for x in (2,4):add(miss('W1',7,x))
        for x in (2,4,5):add([-P['E3'][8][x],-E[P['E3'][8-x][0]]])
    if stage==1:
        for x in (2,4,5):
            for k,t in [('W3',11),('W2',12)]:add(miss(k,t,x))
    if stage==2:
        for p in miss('W3',11,4):add([-p])
        for k,t in [('W2',11),('E3',12)]:add(miss(k,t,2))
    s.conf_budget(100000)
    q=s.solve_limited()
    item=[stage,str(q),s.accum_stats()]
    print(item)
    s.delete()
    return item
if __name__=='__main__':file.with_suffix('.json').write_text(json.dumps(list(map(check,range(3)))))
