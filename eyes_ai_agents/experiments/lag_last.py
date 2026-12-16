from lag_native import *
file=Path(__file__)
def runlast(i):
    s,H,P,E,R=encode()
    for j in range(83):s.add_clause([H[j],H[j-1],H[j-2]])
    if i>=0:
        for k,t,h in list(pins())[0]:s.add_clause([P[k][t][h]])
        k,t,h=[('W1',7,2),('W1',7,4),('E3',8,2),('E3',8,4),('E3',8,5)][i]
        s.add_clause([P[k][t][h]])
        s.add_clause([E[P[k][t-h][0]]])
    s.conf_budget(500000 if i>=0 else 1200000)
    q=s.solve_limited()
    item=[i,str(q),s.accum_stats()]
    print(item,flush=True)
    s.delete()
    return item
if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=6) as ex:
        out=list(ex.map(runlast,range(-1,5)))
    file.with_suffix('.json').write_text(json.dumps(out))
