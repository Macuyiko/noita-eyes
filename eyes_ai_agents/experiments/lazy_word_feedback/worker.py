import hashlib,json,os,sys,time
from pathlib import Path
import z3
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def regex(auto,alphabet):
    branches=[[] for _ in range(auto['states'])];terminal=set();full=[];prefix=[]
    for a,c,b in auto['transitions']:
        if c==len(alphabet)-1:assert b==auto['root'];terminal.add(a)
        else:assert b<a;branches[a].append((c,b))
    empty=z3.Re('');none=z3.Empty(z3.ReSort(z3.StringSort()))
    def union(parts):return z3.Union(*parts) if len(parts)>1 else parts[0] if parts else none
    for state in range(auto['states']):
        full.append(union(([empty] if state in terminal else [])+[z3.Concat(z3.Re(alphabet[c]),full[b]) for c,b in branches[state]]))
        prefix.append(union([empty]+[z3.Concat(z3.Re(alphabet[c]),prefix[b]) for c,b in branches[state]]))
    language=z3.Concat(z3.Star(z3.Concat(full[auto['root']],z3.Re(' '))),prefix[auto['root']])
    return language,full,prefix
def build(job):
    n=job['n'];alphabet=job['alphabet'];size=len(alphabet);solver=z3.Solver();solver.set(timeout=job['timeout_ms'],max_memory=2048,random_seed=344)
    q=[z3.Int(f'q{i}') for i in range(n)];inc=[z3.Int(f's{i}') for i in range(size)]
    solver.add(*[z3.And(v>=0,v<n) for v in q],z3.Distinct(q),q[0]==0,q[1]==1,*[z3.And(v>0,v<n) for v in inc],z3.Distinct(inc))
    language,full,prefix=regex(job['automaton'],alphabet);edgevars={};texts=[]
    for index,row in enumerate(job['prefixes']):
        text=z3.String(f'text{index}');texts.append(text);solver.add(z3.Length(text)==len(row)-1,z3.InRe(text,language))
        for pos,(a,b) in enumerate(zip(row,row[1:])):
            if (a,b) not in edgevars:
                char=z3.String(f'p{a}_{b}');d=z3.Int(f'd{a}_{b}');wrap=z3.Bool(f'w{a}_{b}');solver.add(d==q[b]-q[a]+z3.If(wrap,n,0),d>0,d<n,z3.Length(char)==1,z3.Or(*[z3.And(char==alphabet[c],d==inc[c]) for c in range(size)]));edgevars[a,b]=char
            solver.add(z3.SubString(text,pos,1)==edgevars[a,b])
    if 'fixed_q' in job:solver.add(*[v==value for v,value in zip(q,job['fixed_q'])])
    if 'fixed_increments' in job:solver.add(*[v==value for v,value in zip(inc,job['fixed_increments'])])
    return solver,q,inc,texts,(language,full,prefix)
def main():
    path=Path(sys.argv[1]);out=Path(sys.argv[2]);job=json.loads(path.read_text());start=time.perf_counter();solver,q,inc,texts,grammar=build(job);built=time.perf_counter();formula=solver.to_smt2().encode();out.with_suffix('.smt2').write_bytes(formula);print('BUILT',os.getpid(),len(formula),flush=True)
    t=time.perf_counter();answer=solver.check();ended=time.perf_counter();r={'status':str(answer),'q':None,'increments':None,'train_texts':None,'job_sha256':sha(path),'worker_sha256':sha(Path(__file__)),'formula_sha256':hashlib.sha256(formula).hexdigest(),'formula_bytes':len(formula),'version':z3.get_version_string(),'build_seconds':built-start,'solver_seconds':ended-t,'statistics':str(solver.statistics()),'reason_unknown':solver.reason_unknown() if answer==z3.unknown else None,'worker_pid':os.getpid(),'worker_executable':sys.executable}
    if answer==z3.sat:
        m=solver.model();r['q']=[m.eval(v).as_long() for v in q];r['increments']=[m.eval(v).as_long() for v in inc];r['train_texts']=[m.eval(v).as_string() for v in texts];r['key_sha256']=hashlib.sha256(json.dumps([r['q'],r['increments']],separators=(',',':')).encode()).hexdigest()
    out.write_text(json.dumps(r,indent=2)+'\n');print(r['status'],r['solver_seconds'],flush=True)
if __name__=='__main__':main()
