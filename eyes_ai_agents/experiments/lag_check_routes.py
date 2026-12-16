from lag_native_run import *
file=Path(__file__)
def check():
    space=vars(lag_dense).copy()
    exec(inspect.getsource(lag_dense.encode).replace('return sol,H','return sol,H,pp,events,root'),space)
    s,H,P,E,R=space['encode'](limit=29)
    for i,a in enumerate(pins()):
        block=[-P[k][t][h]for k,t,h in a]
        if i:s.add_clause(block)
        else:
            for k,t,h in [('W1',7,2),('W1',7,4),('E3',8,2),('E3',8,4),('E3',8,5)]:
                s.add_clause(block+[-P[k][t][h],-E[P[k][t-h][0]]])
    s.conf_budget(50000)
    q=s.solve_limited()
    item=[str(q),s.accum_stats()]
    print(item)
    s.delete()
    file.with_suffix('.json').write_text(json.dumps(item))
if __name__=='__main__':check()
