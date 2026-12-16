from shuffle_tree import *
from ortools.sat.python import cp_model
def solve(where,limit=180):
    m=cp_model.CpModel()
    ranks={k:[m.new_int_var(0,82,f'{k}{i}') for i in range(83)] for k in ['root']+list(where)}
    for row in ranks.values():m.add_all_different(row)

    def frame(k,i):return k if k in where and i>where[k] else 'root'
    def read(k,i):return ranks[frame(k,i)][data[k][i]]-i%83
    for name,(a,i,b,j,n) in windows.items():
        for t in range(int(name=='W1S'),n):
            m.add(read(a,i+t)-read(b,j+t)==83*m.new_int_var(-1,1,'wrap'))
    special=[]
    for k,i in where.items():
        h=m.new_int_var(0,82,'h')
        m.add_modulo_equality(h,read(k,i)+83,83)
        special.append(h)
    m.add(special[0]==special[1])
    transition=[m.new_int_var(0,82,f'b{j}') for j in range(83)]
    m.add_all_different(transition)
    involved={k:set() for k in where}
    for name,(a,i,b,j,n) in windows.items():
        for t in range(int(name=='W1S'),n):
            for k,u in ((a,i+t),(b,j+t)):
                if frame(k,u) in where:involved[k].add(data[k][u])
    for k,i in where.items():
        for c in range(83):
            x=m.new_int_var(0,82,'x');y=m.new_int_var(0,82,'y')
            m.add_modulo_equality(x,ranks['root'][c]+83-i,83)
            m.add_modulo_equality(y,ranks[k][c]+83-i-1,83)
            m.add_element(x,transition,y)
    for k,n in [(k,len(row)) for k,row in data.items()]:
        for i in range(n):
            if where.get(k)!=i:
                for h in special:
                    m.add(read(k,i)!=h);m.add(read(k,i)+83!=h)
    m.add(special[0]==0)
    old=json.loads(Path(__file__).with_name('shuffle_two_reads.json').read_bytes())['key']
    penalty=[]
    for j in range(83):
        b=m.new_bool_var(f'move{j}')
        penalty.append(b)
        m.add(transition[j]!=(j-1)%83).only_enforce_if(b)
        m.add(transition[j]==(j-1)%83).only_enforce_if(b.Not())
        m.add_hint(transition[j],old['rows'][1].index(j))
        m.add_hint(ranks['root'][j],old['deck'].index(j))
        for k,i in where.items():
            pos=old['rows'][1].index((old['deck'].index(j)-i)%83)
            m.add_hint(ranks[k][j],(pos+i+1)%83)
    for k,i in where.items():
        flags=[]
        for c in range(83):
            b=m.new_bool_var('changed')
            m.add(ranks[k][c]!=ranks['root'][c]).only_enforce_if(b)
            m.add(ranks[k][c]==ranks['root'][c]).only_enforce_if(b.Not())
            flags.append(b)
        m.add(sum(flags)==sum(penalty))
    m.minimize(sum(penalty))
    s=cp_model.CpSolver()
    s.parameters.num_search_workers=8
    s.parameters.max_time_in_seconds=limit
    class Report(cp_model.CpSolverSolutionCallback):
        def on_solution_callback(self):
            print(self.objective_value,self.best_objective_bound,self.wall_time,flush=True)
    s.parameters.log_search_progress=True
    s.parameters.log_to_stdout=False
    s.log_callback=lambda msg:print(msg,flush=True) if 'Starting search' in msg else None
    status=s.solve(m,Report())
    print('bound',s.best_objective_bound,flush=True)
    print(where,s.status_name(status),s.wall_time,flush=True)
    if status not in (cp_model.OPTIMAL,cp_model.FEASIBLE):return
    order={k:sorted(range(83),key=lambda j:s.value(v[j])) for k,v in ranks.items()}
    def state(k,i):
        d=order[k];t=i%83;return d[t:]+d[:t]
    rows=[list(range(1,83))+[0]];classes=[0]*83
    for k,h in zip(where,special):
        i=where[k]
        classes[s.value(h)]=1
        old=state('root',i)
        step=[old.index(c) for c in state(k,i+1)]
        if len(rows)==1:rows.append(step)
        else:assert rows[1]==step
    return dict(deck=order['root'],rows=rows,classes=classes)
def main():
    from shuffle_three_exceptions import replay
    for where in [dict(E2=25,W4=21)]:
        key=solve(where)
        if key:
            inputs=replay(key)
            path=Path(__file__)
            path.with_suffix('.json').write_text(json.dumps(dict(coordinates='raw zero-based header-inclusive common raw0',where=where,windows=windows,key=key,inputs=inputs,key_hash=sha256(json.dumps(key).encode()).hexdigest(),hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in [src,path,p,prior,path.with_name('shuffle_three_exceptions.py')]}),indent=1))
            for k,xx in inputs.items():print(k,[(i,h) for i,h in enumerate(xx) if key['classes'][h]])
            return
if __name__=='__main__':main()
