from lag_native import *
import inspect,lag_dense
file=Path(__file__)
def trial(i):
    a=list(pins())[i]
    use_old=i in (1,4,5)
    fn=encode
    if use_old:
        space=vars(lag_dense).copy()
        exec(inspect.getsource(lag_dense.encode).replace('return sol,H','return sol,H,pp,events,root'),space)
        fn=space['encode']
    s,H,P,E,R=fn()
    for k,t,h in a:s.add_clause([P[k][t][h]])
    for j in range(83):s.add_clause([H[j],H[j-1],H[j-2]])
    s.conf_budget(500000)
    q=s.solve_limited()
    item=[i,use_old,str(q),s.accum_stats()]
    print(item,flush=True)
    s.delete()
    return item
if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=8) as ex:
        out=list(ex.map(trial,range(8)))
    file.with_suffix('.json').write_text(json.dumps(out))
