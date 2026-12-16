from lag_chain import *
import inspect,lag_chain
file=Path(__file__)
def trial(u):
    space=vars(lag_chain).copy()
    exec(inspect.getsource(encode).replace('return sol,H,pp,events,root','return sol,H,pp,events,victims'),space)
    s,H,P,E,V=space['encode']()
    if u:
        for j in range(83):s.add_clause([H[j],H[j-1],H[j-2]])
    for c,start,k,l,t in [(29,3,'W1','E3',7),(26,6,'W3','W2',11),(60,6,'W2','E3',11)]:
        assert D[k][t]==D[l][t+1]==c
        choices=[]
        if c==60:choices.append(E[P['E3'][7][0]])
        for panel,end in [(k,t),(l,t+1)]:
            for j in range(8 if c==60 and panel=='E3' else start,end-1):
                y=s.nof_vars()+1
                s.add_clause([-y,P[panel][end][end-j]])
                s.add_clause([-y,V[P[panel][j][0],c]])
                choices.append(y)
        s.add_clause(choices)
    s.conf_budget(300000)
    q=s.solve_limited()
    item=[u,str(q),s.accum_stats()]
    print(item,flush=True)
    s.delete()
    return item
if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=2)as ex:out=list(ex.map(trial,[0,1]))
    file.with_suffix('.json').write_text(json.dumps(out))
