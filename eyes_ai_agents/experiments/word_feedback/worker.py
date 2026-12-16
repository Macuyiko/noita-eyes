import hashlib,json,os,sys,time
from pathlib import Path
import ortools
from ortools.sat.python import cp_model
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def build(job):
    n=job['n'];size=job['size'];m=cp_model.CpModel();q=[m.new_int_var(0,n-1,f'q{i}') for i in range(n)];inc=[m.new_int_var(1,n-1,f's{i}') for i in range(size)]
    m.add_all_different(q);m.add_all_different(inc);m.add(q[0]==0);m.add(q[1]==1);edgevars={};plaintext=[]
    for ri,row in enumerate(job['prefixes']):
        chars=[]
        for a,b in zip(row,row[1:]):
            if (a,b) not in edgevars:
                p=m.new_int_var(0,size-1,f'p{a}_{b}');d=m.new_int_var(1,n-1,f'd{a}_{b}');wrap=m.new_bool_var(f'w{a}_{b}');m.add(d==q[b]-q[a]+n*wrap);m.add_element(p,inc,d);edgevars[a,b]=p
            chars.append(edgevars[a,b])
        auto=job['automaton'];m.add_automaton(chars,auto['root'],auto['final_states'],auto['transitions']);plaintext.append(chars)
    if 'fixed_q' in job:
        for a,v in zip(q,job['fixed_q']):m.add(a==v)
    if 'fixed_increments' in job:
        for a,v in zip(inc,job['fixed_increments']):m.add(a==v)
    return m,q,inc,plaintext
def main():
    inp=Path(sys.argv[1]);out=Path(sys.argv[2]);job=json.loads(inp.read_text());start=time.perf_counter();m,q,inc,plain=build(job);built=time.perf_counter();formula=out.with_suffix('.model.pb');assert m.export_to_file(str(formula));proto=formula.read_bytes()
    solver=cp_model.CpSolver();solver.parameters.max_time_in_seconds=job['seconds'];solver.parameters.max_memory_in_mb=2048;solver.parameters.num_search_workers=1;solver.parameters.random_seed=343
    print('BUILT',os.getpid(),len(proto),len(q),sum(map(len,plain)),flush=True);t=time.perf_counter();status=solver.solve(m);ended=time.perf_counter();name=solver.status_name(status)
    r={'status':name,'q':None,'increments':None,'train_plaintext':None,'job_sha256':sha(inp),'worker_sha256':sha(Path(__file__)),'formula_sha256':hashlib.sha256(proto).hexdigest(),'formula_bytes':len(proto),'version':ortools.__version__,'build_seconds':built-start,'solver_seconds':ended-t,'native_stats':solver.response_stats(),'parameters':str(solver.parameters),'worker_pid':os.getpid(),'worker_executable':sys.executable}
    if status in [cp_model.OPTIMAL,cp_model.FEASIBLE]:
        r['q']=[solver.value(v) for v in q];r['increments']=[solver.value(v) for v in inc];r['train_plaintext']=[[solver.value(v) for v in row] for row in plain];r['key_sha256']=hashlib.sha256(json.dumps([r['q'],r['increments']],separators=(',',':')).encode()).hexdigest()
    out.write_text(json.dumps(r,indent=2)+'\n');print(name,r['solver_seconds'],flush=True)
if __name__=='__main__':main()
