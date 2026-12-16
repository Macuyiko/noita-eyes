from lag_chain import *
import inspect,lag_chain
file=Path(__file__)
def trial(args):
    k,t,h="W3",11,4
    space=vars(lag_chain).copy()
    exec(inspect.getsource(encode).replace('return sol,H,pp,events,root','return sol,H,pp,events,victims'),space)
    s,H,P,E,V=space['encode']()
    for j in range(83):s.add_clause([H[j],H[j-1],H[j-2]])
    for panel,i,x in list(pins())[0]:s.add_clause([P[panel][i][x]])
    w=P['W1']
    s.add_clause([w[7][2],w[7][4]])
    for x in [2,4]:s.add_clause([-w[7][x],V[w[7-x][0],29]])
    s.add_clause([P[k][t][h]])
    s.add_clause([V[P[k][t-h][0],26]])
    x,k,t,h=args
    s.add_clause([w[7][x]])
    s.add_clause([P[k][t][h]])
    s.add_clause([V[P[k][t-h][0],60]])
    s.conf_budget(250000)
    q=s.solve_limited()
    item=[args,str(q),s.accum_stats()]
    print(item,flush=True)
    s.delete()
    return item
if __name__=='__main__':
    assert D['W3'][1:6]==D['W2'][1:6] and D['W3'].index(26,1)==11 and D['W2'].index(26,1)==12
    with ProcessPoolExecutor(max_workers=6) as ex:
        out=list(ex.map(trial,[(x,k,t,2)for x in [2,4]for k,t in [('E3',12),('W2',11)]]))
    file.with_suffix('.json').write_text(json.dumps(out))
