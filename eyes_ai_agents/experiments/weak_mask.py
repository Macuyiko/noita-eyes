from weak_time import *
V=Path(__file__);J=V.with_name('weak_time.json')
T.L.cells=cells
T.F.eq=[(u,v) for u,v,d in fixed]+[(g[0],x) for g in cells.values() for x in g[1:]]
def local(ev):
    save=T.L.R['E2']
    row=save.copy();row[112]=83
    T.L.R['E2']=row
    try:return T.L.preliminary(ev,0)
    finally:T.L.R['E2']=save
if __name__=='__main__':
    jobs=[tuple(map(tuple,x['events'])) for x in json.loads(J.read_bytes())['results'][:160]]
    print([x for x in jobs if local(x)])
