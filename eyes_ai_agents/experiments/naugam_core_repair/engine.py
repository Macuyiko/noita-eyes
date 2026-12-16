import json,time
from pathlib import Path
import pycryptosat
from ortools.sat.python import cp_model

def save(path,x):Path(path).write_text(json.dumps(x,indent=2)+'\n')

def guarded(c,z,predicted):
    guards=[];base_n=c.n;base_m=len(c.clauses)
    for q,code in enumerate(predicted):
        g=c.var();guards.append(g)
        for bit,v in enumerate(z['root'][q]):c.clause(-g,v if code>>bit&1 else-v)
    z.update(physical_variables=base_n,physical_clauses=base_m,guards=guards,predicted=predicted,variables=c.n,clauses=len(c.clauses))
    return guards

def search(clauses,z,folder,threads=16,budget=600,max_iterations=4096,verbose=1,core_oracle=None):
    folder=Path(folder);folder.mkdir(exist_ok=True);guards=z['guards'];n=len(guards);lookup={v:i for i,v in enumerate(guards)}
    solver=pycryptosat.Solver(threads=threads,verbose=verbose);load=time.perf_counter();solver.add_clauses(clauses);loaded=time.perf_counter()-load
    begin=time.perf_counter();cores=[];history=[];released=[];stop='ITERATION_CAP';answer=None
    with(folder/'master.log').open('w')as logfile:
        for iteration in range(max_iterations):
            remaining=budget-(time.perf_counter()-begin)
            if remaining<=0:stop='TIME_GUARD';break
            if not cores:master=dict(status='TRIVIAL_OPTIMAL',released=[],objective=0,wall_time=0,branches=0,conflicts=0)
            else:
                model=cp_model.CpModel();x=[model.new_bool_var(f'unlock_{q}')for q in range(n)]
                for core in cores:model.add(sum(x[q]for q in core)>=1)
                model.minimize(sum(x));cp=cp_model.CpSolver();cp.parameters.num_search_workers=16 if threads>1 else 1
                cp.parameters.max_time_in_seconds=min(5,remaining);cp.parameters.random_seed=915;cp.parameters.log_search_progress=True;cp.parameters.log_to_stdout=False
                logfile.write(f'\nITERATION {iteration} cores {len(cores)}\n');logfile.flush()
                def log(line):logfile.write(line);logfile.flush()
                cp.log_callback=log;status=cp.solve(model)
                master=dict(status=cp.status_name(status),wall_time=cp.wall_time,branches=cp.num_branches,conflicts=cp.num_conflicts,
                            response=cp.response_stats(),objective=cp.objective_value,best_bound=cp.best_objective_bound)
                if status not in [cp_model.OPTIMAL,cp_model.FEASIBLE]:
                    history.append(dict(iteration=iteration,master=master,elapsed=time.perf_counter()-begin));stop='UNKNOWN_MASTER';break
                released=[q for q in range(n)if cp.boolean_value(x[q])];master['released']=released
                assert all(set(released)&set(core)for core in cores)and len(released)==round(master['objective'])
            assumptions=[v for q,v in enumerate(guards)if q not in released]
            remaining=budget-(time.perf_counter()-begin)
            if remaining<=0:
                history.append(dict(iteration=iteration,master=master,elapsed=time.perf_counter()-begin));stop='TIME_GUARD';break
            start=time.perf_counter();sat,assignment=solver.solve(assumptions=assumptions,time_limit=remaining)
            record=dict(iteration=iteration,master=master,assumptions=assumptions,native_status='SAT'if sat is True else'UNSAT'if sat is False else'UNKNOWN',native_seconds=time.perf_counter()-start)
            if sat is False:
                raw=solver.get_conflict();assert raw and all(-v in assumptions for v in raw),raw
                core=sorted({lookup[-v]for v in raw});assert not set(core)&set(released)
                if core_oracle is not None:core_oracle(core)
                record.update(raw_core=raw,core=core);cores.append(core)
            elif sat is True:
                answer=bytearray(bool(v)for v in assignment);(folder/'model.bin').write_bytes(answer);stop='SAT'
            else:stop='UNKNOWN_NATIVE'
            record['elapsed']=time.perf_counter()-begin;history.append(record)
            save(folder/'progress.json',dict(iteration=iteration,cores=len(cores),released=len(released),status=record['native_status'],elapsed=record['elapsed']))
            if iteration%16==0:print('CORE',folder.name,iteration,'released',len(released),'status',record['native_status'],'seconds',round(record['elapsed'],3),flush=True)
            if sat is not False:break
    out=dict(status=stop,load_seconds=loaded,search_seconds=time.perf_counter()-begin,threads=threads,cores=cores,history=history,model_found=answer is not None)
    save(folder/'native.json',out);return out,answer
