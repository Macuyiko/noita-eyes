from fresh_inputs import *
from ortools.sat.python import cp_model
R=Path(__file__)
data=json.loads(C.read_bytes())['full']
es=policies(data)[1]
def model(rows,edges):
 m=cp_model.CpModel()
 cells=sorted({u for e in edges for u in e[:2]})
 labels=sorted({rows[k][i-d] for k,i in cells for d in (0,1)})
 r={x:m.new_int_var(0,82,f'x{x}') for x in labels}
 m.add_all_different(list(r.values()));m.add(r[26]==0)
 # T=82-u where u=minus the constant in shift[h]=h+constant
 T=m.new_int_var(0,82,'T')
 b={v:m.new_bool_var(str(v)) for k,i in cells for v in [(k,i),(k,i-1)]}
 h={};gaps={}
 for k,i in cells:
    x,y=rows[k][i-1:i+1]
    if (x,y) not in gaps:
        d=m.new_int_var(1,82,'gap')
        m.add(d==r[y]-r[x]+83*m.new_bool_var('wrap'))
        gaps[x,y]=d
    d=gaps[x,y];prev=b[k,i-1];now=b[k,i]
    # Before read, relative position of hidden card is 82-T+prev mod 83.
    # After read v=h+now and gap is v-(82-T+prev) modulo 83.
    h[k,i]=m.new_int_var(0,81,'head')
    m.add(d==h[k,i]+now-82+T-prev+83*m.new_int_var(0,2,'wind'))
    special=m.new_bool_var('zero')
    m.add(T==0).only_enforce_if(special);m.add(T>0).only_enforce_if(~special)
    m.add(h[k,i]>=82-T+prev).only_enforce_if([~special,now])
    m.add(h[k,i]<82-T+prev).only_enforce_if([~special,~now])
    m.add(now==prev).only_enforce_if(special)
 for u,v,*_ in edges:m.add(h[u]==h[v])
 return m,r,T,h,b
def run(rows,edges,limit,path):
 m,r,T,h,b=model(rows,edges)
 sol=cp_model.CpSolver()
 sol.parameters.num_search_workers=12;sol.parameters.max_time_in_seconds=limit
 sol.parameters.log_search_progress=True;sol.parameters.log_to_stdout=False
 with path.open('w') as f:
    sol.log_callback=lambda s:f.write(s+'\n')
    st=sol.solve(m)
 out=dict(status=sol.status_name(st),time=sol.wall_time,branches=sol.num_branches)
 if st in (cp_model.OPTIMAL,cp_model.FEASIBLE):
    out.update(T=sol.value(T),ranks={x:sol.value(v) for x,v in r.items()},heads={str(x):sol.value(v) for x,v in h.items()})
 return out
if __name__=='__main__':
 result=run(data,es,45,R.with_suffix('.log'))
 print(result['status'],result['time'],result['branches'])
 R.with_suffix('.json').write_text(json.dumps(result))
