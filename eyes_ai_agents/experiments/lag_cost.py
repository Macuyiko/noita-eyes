from lag_open import *
from lag_reunion import *
file=Path(__file__)
def lower():
    s,H,P,E,V=build(limit=9)
    effective=[]
    for seq in P.values():
        for j in range(2,8):
            v=s.nof_vars()+1
            s.add_clause([-seq[j][0],seq[j-1][0],v])
            effective.append(v)
    for clause in CardEnc.atmost(effective,2,top_id=s.nof_vars(),encoding=1).clauses:s.add_clause(clause)
    s.conf_budget(100000)
    q=s.solve_limited()
    item=[str(q),s.accum_stats()]
    print(item,flush=True)
    s.delete()
    file.with_suffix('.json').write_text(json.dumps(item))
if __name__=='__main__':lower()
