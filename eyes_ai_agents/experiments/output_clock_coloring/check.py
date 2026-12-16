"""Independent raw graph/CNF/coloring audit and external proof verification."""
from concurrent.futures import ThreadPoolExecutor
import gzip,hashlib,itertools,json,subprocess,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
CHECKER=ROOT/'experiments/ordered_unsat_proof/drat-trim.exe'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def raw_graph(rows,skip):
    occ={}
    for n,row in rows.items():
        for i in range(skip,len(row)-1):
            a,b=row[i],row[i+1];assert a!=b
            edge=(min(a,b),max(a,b));occ.setdefault(edge,[]).append([n,i,i+1])
    return occ
def cnf(n,edges,k,anchor):
    clauses=[]
    for x in range(n):
        block=list(range(x*k+1,(x+1)*k+1));clauses.append(block)
        for a,b in itertools.combinations(block,2):clauses.append([-a,-b])
    for x,y in edges:
        clauses.extend([[-1-x*k-c,-1-y*k-c]for c in range(k)])
    for c,x in enumerate(anchor):clauses.append([1+x*k+c])
    order=list(anchor)+[x for x in range(n)if x not in anchor]
    for i,x in enumerate(order):
        for c in range(len(anchor),k):clauses.append([-1-x*k-c]+[y*k+c for y in order[:i]])
    return clauses
def parse(raw):
    lines=raw.decode().splitlines();header=lines[0].split();assert header[:2]==['p','cnf'];out=[]
    for line in lines[1:]:
        ls=list(map(int,line.split()));assert ls[-1]==0 and all(ls[:-1]);out.append(ls[:-1])
    assert len(out)==int(header[3]);return int(header[2]),out
def verify_proof(rec):
    name=rec['name'];path=HERE/(name+'.cnf');path.write_bytes(gzip.open(HERE/(name+'.cnf.gz'),'rb').read())
    proof=HERE/(name+'.drup');assert sha(proof)==rec['proof_sha256'];start=time.monotonic()
    try:
        p=subprocess.run([str(CHECKER),str(path),str(proof)],capture_output=True,text=True,timeout=30)
        out=p.stdout+p.stderr;(HERE/(name+'.proof.log')).write_text(out)
        passed=p.returncode==0 and 's VERIFIED'in out
        return dict(name=name,status='CHECKED_UNSAT'if passed else 'FAILED',seconds=time.monotonic()-start,exit_code=p.returncode,log_sha256=sha(HERE/(name+'.proof.log')))
    except subprocess.TimeoutExpired:return dict(name=name,status='UNKNOWN_PROOF_TIMEOUT')
def main():
    result=json.loads((HERE/'result.json').read_bytes());inp=json.loads((HERE/'inputs.json').read_bytes())
    for p,h in result['hashes'].items():assert sha(ROOT/p)==h
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    controls=json.loads((ROOT/'experiments/short_lag_resync_audit/controls.json').read_bytes())
    for name,case in inp.items():
        actual=raw_graph(rows,case['skip']);edges=sorted(actual)
        assert edges==list(map(tuple,case['edges']))
        assert case['occurrences']==[dict(edge=list(e),cells=actual[e])for e in edges]
        assert all(raw_graph(c['full'],case['skip']).keys()==actual.keys()for c in controls[:2])
        edge_set=set(edges);anchor=case['clique']
        assert len(anchor)==len(set(anchor)) and all(tuple(sorted(p))in edge_set for p in itertools.combinations(anchor,2))
        color=case['greedy_coloring'];assert all(color[a]!=color[b]for a,b in edges)
    # Replay every tiny oracle by brute force, separately from the SAT library.
    calibration=json.loads((HERE/'calibration.json').read_bytes())
    for c in calibration:
        possible=any(all(col[a]!=col[b]for a,b in c['edges'])for col in itertools.product(range(c['k']),repeat=c['n']))
        assert possible==c['expected']
    for rec in result['records']:
        case=inp[rec['name'].split('_')[0]];k=rec['k']
        raw=gzip.open(HERE/(rec['name']+'.cnf.gz'),'rb').read();assert hashlib.sha256(raw).hexdigest()==rec['cnf_sha256']
        top,clauses=parse(raw);assert top==83*k==rec['variables'] and clauses==cnf(83,case['edges'],k,case['clique']) and len(clauses)==rec['clauses']
        if rec['status']=='SAT':
            color=rec['coloring'];assert len(color)==83 and all(0<=c<k for c in color)
            assert hashlib.sha256(json.dumps(color).encode()).hexdigest()==rec['coloring_sha256']
            selected={1+x*k+c for x,c in enumerate(color)}
            assert all(any((l in selected)if l>0 else (-l not in selected)for l in clause)for clause in clauses)
            assert all(color[a]!=color[b]for a,b in case['edges'])
    with ThreadPoolExecutor(max_workers=4)as pool:proofs=list(pool.map(verify_proof,[r for r in result['records']if r['status']=='UNSAT_UNCERTIFIED']))
    checked={p['name']for p in proofs if p['status']=='CHECKED_UNSAT'};bounds={}
    for name,case in inp.items():
        lower=max([len(case['clique'])]+[r['k']+1 for r in result['records']if r['name'].startswith(name+'_')and r['name']in checked])
        upper=min([max(case['greedy_coloring'])+1]+[r['k']for r in result['records']if r['name'].startswith(name+'_')and r['status']=='SAT'])
        assert lower<=upper;bounds[name]=dict(lower=lower,upper=upper,exact=lower==upper)
    assert bounds=={'full':{'lower':7,'upper':7,'exact':True},'body':{'lower':7,'upper':7,'exact':True}}
    out=dict(passed=all(p['status']=='CHECKED_UNSAT'for p in proofs),proofs=proofs,bounds=bounds,tiny_oracles=len(calibration),
             hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p)for p in [HERE/'check.py',HERE/'result.json',HERE/'inputs.json',CHECKER]})
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
