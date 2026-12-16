from lag_native import *
file=Path(__file__)
def check():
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
    for k,n in [('W1',28),('E2',27),('W2',6),('E3',8)]:
        P[k]={};r=D[k]
        for t in range(1,n+1):
            a=tuple(r[1:t]);b=a+(r[t],)
            if a not in states:
                states[a]={c:one()for c in [29,52,69,75]}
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
    for i,a in enumerate(pins()):
        block=[-P[k][t][h]for k,t,h in a]
        if i:add(block)
        else:
            for k,t,h in [('W1',7,2),('W1',7,4),('E3',8,2),('E3',8,4),('E3',8,5)]:
                add(block+[-P[k][t][h],-E[P[k][t-h][0]]])
    s.conf_budget(100000)
    q=s.solve_limited()
    item=[str(q),s.accum_stats()]
    print(item)
    s.delete()
    file.with_suffix('.json').write_text(json.dumps(item))
if __name__=='__main__':check()
