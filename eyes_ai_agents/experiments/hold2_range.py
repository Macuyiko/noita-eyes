from hold2_half import *
import inspect,hold2_half
src=Path(__file__)
def tighten():
    p,groups=components(T)
    assert len({(p[x]-t+1)%41 for (k,t),x in T.items() if x in groups[0]})==41
    env=vars(hold2_half).copy()
    string=inspect.getsource(model).replace('    atmost(sum(E,[]),K)','''    dup=[]
    for a,b in E:
        add([a,b])
        w=v();dup.append(w)
        add([-a,-b,w]);add([-w,a]);add([-w,b])
    atmost(dup,K-41)''')
    exec(string,env)
    return env['model']
def attempt(k):
    s,_,get=tighten()(k)
    s.conf_budget(180000)
    q=s.solve_limited()
    item=[k,str(q),s.accum_stats(),get() if q else None]
    print(item[:3],flush=True);s.delete()
    src.with_name('hold2_range_'+str(k)+'.json').write_text(json.dumps(item))
if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=8)as ex:list(ex.map(attempt,[43,44,45,46,50,60,74,80]))
