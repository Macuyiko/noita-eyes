"""Independent unary-counter semantics, full CNFs and readout-source audit."""
from concurrent.futures import ThreadPoolExecutor
import gzip,hashlib,importlib.util,itertools,json,subprocess,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
HP=ROOT/'experiments/output_clock_coloring/check.py'
sp=importlib.util.spec_from_file_location('independent_clock_graph_audit',HP);prior=importlib.util.module_from_spec(sp);sp.loader.exec_module(prior)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def directed(rows,skip):return sorted({(a,b)for row in rows.values()for a,b in zip(row[skip:],row[skip+1:])})
def regenerate(n,k,edges,cap,anchor):
    und=sorted({(min(c,d),max(c,d))for c,d in edges});clauses=prior.cnf(n,und,k,anchor)
    av=lambda s,d:n*k+1+s*n+d
    grid=lambda s,i,j:n*k+k*n+1+s*(n+1)*(cap+2)+i*(cap+2)+j
    for s in range(k):
        clauses.extend([[-1-d*k-s,-av(s,d)]for d in range(n)])
        clauses.extend([[-1-c*k-s,av(s,d)]for c,d in edges])
    for s in range(k):
        clauses.extend([[grid(s,i,0)]for i in range(n+1)])
        clauses.extend([[-grid(s,0,j)]for j in range(1,cap+2)])
        for i in range(1,n+1):
            for j in range(1,cap+2):
                previous=grid(s,i-1,j);incoming=av(s,i-1);lower=grid(s,i-1,j-1);new=grid(s,i,j)
                clauses.extend([[-previous,new],[-incoming,-lower,new],[-new,previous,incoming],[-new,previous,lower]])
        clauses.append([-grid(s,n,cap+1)])
    top=n*k+k*n+k*(n+1)*(cap+2)
    return top,clauses,av,grid
def assignment(n,k,edges,cap,h,anchor):
    # Color names normalized independently: clique first, then first occurrence.
    rename={}
    for c,v in enumerate(anchor):assert h[v]not in rename;rename[h[v]]=c
    for v in list(anchor)+[x for x in range(n)if x not in anchor]:
        if h[v]not in rename:rename[h[v]]=len(rename)
    normalized=[rename[c]for c in h];top,clauses,av,grid=regenerate(n,k,edges,cap,anchor);values=[False]*(top+1)
    for c,s in enumerate(normalized):values[1+c*k+s]=True
    supports=[{d for c,d in edges if normalized[c]==s}for s in range(k)]
    for s in range(k):
        for d in supports[s]:values[av(s,d)]=True
        for i in range(n+1):
            count=len({d for d in supports[s]if d<i})
            for j in range(cap+2):values[grid(s,i,j)]=count>=j
    return values,clauses
def counter_truth():
    # Functional recurrence z = a OR (b AND c), all sixteen assignments.
    clauses=[[-1,4],[-2,-3,4],[-4,1,2],[-4,1,3]]
    for bits in itertools.product((False,True),repeat=4):
        v=(False,)+bits;assert all(any(v[abs(l)]==(l>0)for l in c)for c in clauses)==(bits[3]==(bits[0]or(bits[1]and bits[2])))
    tested=0
    for cap in range(5):
        for bits in itertools.product((0,1),repeat=4):
            grid=[[sum(bits[:i])>=j for j in range(cap+2)]for i in range(5)]
            assert all(grid[i][0]for i in range(5))and not any(grid[0][1:])
            assert all(grid[i][j]==(grid[i-1][j]or(bits[i-1]and grid[i-1][j-1]))for i in range(1,5)for j in range(1,cap+2))
            assert (not grid[4][cap+1])==(sum(bits)<=cap);tested+=1
    return dict(recurrence_assignments=16,counter_inputs=tested)
def proof(rec):
    name=rec['name'];path=HERE/(name+'.cnf');path.write_bytes(gzip.open(HERE/(name+'.cnf.gz'),'rb').read())
    assert sha(HERE/(name+'.drup'))==rec['proof_sha256'];start=time.monotonic()
    try:
        p=subprocess.run([str(prior.CHECKER),str(path),str(HERE/(name+'.drup'))],capture_output=True,text=True,timeout=60)
        out=p.stdout+p.stderr;(HERE/(name+'.proof.log')).write_text(out)
        status='CHECKED_UNSAT'if p.returncode==0 and 's VERIFIED'in out else 'PROOF_FAILED'
        print(name,status,round(time.monotonic()-start,3),flush=True)
        return dict(name=name,status=status,seconds=time.monotonic()-start,exit_code=p.returncode,log_sha256=sha(HERE/(name+'.proof.log')))
    except subprocess.TimeoutExpired:return dict(name=name,status='UNKNOWN_PROOF_TIMEOUT')
def main():
    result=json.loads((HERE/'result.json').read_bytes());inp=json.loads((HERE/'inputs.json').read_bytes())
    for p,h in result['hashes'].items():assert sha(ROOT/p)==h
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    controls_path=ROOT/'experiments/short_lag_resync_audit/controls.json';controls=json.loads(controls_path.read_bytes())
    for skip in (0,1):assert all(directed(c['full'],skip)==directed(rows,skip)for c in controls[:2])
    for src in inp['sources']:
        h=src['h'];tables=src['tables'];assert len(h)==83 and set(h)==set(range(7))
        for s,table in enumerate(tables):assert len(table)==len(set(table))==37 and all(h[c]!=s for c in table)
        for n,ct in src['full'].items():
            state=src['reset'];recovered=[];replay=[]
            for c in ct:recovered.append(tables[state].index(c));state=h[c]
            assert recovered==src['commands'][n]
            state=src['reset']
            for p in src['commands'][n]:c=tables[state][p];replay.append(c);state=h[c]
            assert replay==ct and all(a!=b for a,b in zip(ct,ct[1:]))
    for c in json.loads((HERE/'calibration.json').read_bytes()):
        feasible=any(all(h[a]!=h[b]for a,b in c['edges'])and all(len({b for a,b in c['edges']if h[a]==s})<=c['cap']for s in range(c['k']))for h in itertools.product(range(c['k']),repeat=c['n']))
        assert feasible==c['expected']
    for rec in result['sources']+result['actual']:
        current=rows if rec['name'].startswith(('full','body'))else inp['sources'][int(rec['name'][6])]['full']
        edges=directed(current,rec['skip']);top,clauses,_,_=regenerate(83,7,edges,rec['cap'],rec['anchor'])
        raw=gzip.open(HERE/(rec['name']+'.cnf.gz'),'rb').read();assert hashlib.sha256(raw).hexdigest()==rec['cnf_sha256']
        nt,nc=prior.parse(raw);assert nt==top==rec['variables']and clauses==nc and len(nc)==rec['clauses']
        # Every anchor is a true clique; this makes color normalization sound.
        und={tuple(sorted(e))for e in edges};assert all(tuple(sorted(e))in und for e in itertools.combinations(rec['anchor'],2))
        if rec['name'].startswith('source'):
            src=inp['sources'][int(rec['name'][6])];v,cc=assignment(83,7,edges,rec['cap'],src['h'],rec['anchor'])
            assert cc==clauses and all(any(v[abs(l)]==(l>0)for l in c)for c in clauses)
        if rec['status']=='SAT':
            signed=set(json.loads((HERE/(rec['name']+'.model.json')).read_bytes()));assert sha(HERE/(rec['name']+'.model.json'))==rec['model_sha256']
            assert all(any(l in signed for l in c)for c in clauses)
            h=rec['partition'];assert len(h)==83 and all(0<=s<7 for s in h)
            av=[sorted({d for c,d in edges if h[c]==s})for s in range(7)]
            assert av==rec['availability']and max(map(len,av))<=rec['cap']and all(h[d]!=s for s,row in enumerate(av)for d in row)
    assert result['admitted_caps']==[37,45,55]and len(result['actual'])==6
    with ThreadPoolExecutor(max_workers=4)as pool:proofs=list(pool.map(proof,[r for r in result['actual']if r['status']=='UNSAT_UNCERTIFIED']))
    passed=len(proofs)==6 and all(p['status']=='CHECKED_UNSAT'for p in proofs)
    out=dict(passed=passed,proofs=proofs,counter_truth=counter_truth(),source_cells=2072,
             seven_state_capacity_lower_bound=56 if passed else None,
             hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p)for p in [HERE/'check.py',HERE/'result.json',HERE/'inputs.json',HP,prior.CHECKER,controls_path]})
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
