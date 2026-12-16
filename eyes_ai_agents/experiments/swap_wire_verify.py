"""Independent position encoding in the nonrotating frame, plus direct key audits."""
from swap_wire import data,src,windows,edges,plant
import json,tempfile,subprocess
from hashlib import sha256
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from pysat.solvers import Solver
from pysat.card import CardEnc
from pysat.formula import IDPool
P=Path(__file__)
tool=Path(tempfile.gettempdir())/'eyes1465-drat.exe'
def certify(args):
    d,weak=args
    pairs=edges(weak)
    # Position j at time t occupies physical input j-t mod 83.
    ids=IDPool()
    labels=sorted({data[k][t] for pair in pairs for k,t in pair})
    root={c:[ids.id() for _ in range(83)] for c in labels}
    clauses=[]
    for group in root.values():
        clauses.append(group)
        clauses.extend(CardEnc.atmost(group,1,vpool=ids).clauses)
    for group in zip(*root.values()):clauses.extend(CardEnc.atmost(list(group),1,vpool=ids).clauses)
    look={};toggles={}
    for k in ('E2','W1','W4','E4'):
        ts={i for pair in pairs for a,i in pair if a==k}
        state={data[k][i]:root[data[k][i]][:] for i in ts}
        for t in range(max(ts)+1):
            switch=toggles[k,t]=ids.id()
            if t in ts:
                v=state[data[k][t]];offset=t%83
                look[k,t]=v[offset:]+v[:offset]
            a,b=t%83,(t+d)%83
            for v in state.values():
                x,y=ids.id(),ids.id()
                for u,v0,v1 in [(x,v[a],v[b]),(y,v[b],v[a])]:
                    clauses.extend([[switch,-u,v0],[switch,u,-v0],[-switch,-u,v1],[-switch,u,-v1]])
                v[a],v[b]=x,y
    for a,b in pairs:
        for i,j in zip(look[a]+[toggles[a]],look[b]+[toggles[b]]):clauses.extend([[i,-j],[-i,j]])
    with Solver(name='cadical195',bootstrap_with=clauses,with_proof=True) as sat:
        sat.conf_budget(90000)
        answer=sat.solve_limited()
        res=dict(d=d,weak=weak,status=str(answer),stats=sat.accum_stats())
        if answer is False:
            with tempfile.TemporaryDirectory() as tmp:
                cnf,proof=[Path(tmp)/s for s in ('input.cnf','proof.drat')]
                cnf.write_text(f'p cnf {ids.top} {len(clauses)}\n'+''.join(' '.join(map(str,c))+' 0\n' for c in clauses),newline='\n')
                proof.write_text('\n'.join(sat.get_proof())+'\n',newline='\n')
                check=subprocess.run([str(tool),str(cnf),str(proof)],capture_output=True,timeout=100)
                assert check.returncode==0 and b'VERIFIED' in check.stdout,check.stdout[-500:]
                res['verified']={p.name:sha256(p.read_bytes()).hexdigest() for p in (cnf,proof,tool)}
    print(d,weak,answer,flush=True)
    return res
def replay(d,key):
    assert sorted(key['deck'])==list(range(83)) and len(key['classes'])==83
    reads={}
    for k,row in data.items():
        rank=[key['deck'].index(c) for c in range(83)]
        for t,c in enumerate(row):
            h=reads[k,t]=rank[c]
            if key['classes'][h]:
                a,b=rank.index(0),rank.index(d)
                rank[a],rank[b]=d,0
            rank=[(v-1)%83 for v in rank]
    assert all(reads[a]==reads[b] for a,b in edges(True))
    return reads
def main():
    assert sha256(tool.read_bytes()).hexdigest()=='6345fcfd6477063d742c2d5998f556856ffb5a28a3370446872ff86a16f67918'
    prior=P.with_name('swap_wire_class.json')
    probes=P.with_name('swap_wire_probes.json')
    ds=[]
    for row in json.loads(prior.read_bytes())['results']:
        if row['result']['status']=='True':
            ds.append(row['d']);replay(row['d'],row['result'])
    totals=[0]*94
    for row in json.loads(probes.read_bytes())['results']:
        keys=[replay(row['d'],key) for key in row['keys']]
        for j,t in enumerate(row['status']):
            if isinstance(t,int):
                a,b=map(tuple,row['optional'][j])
                assert keys[t][a]==keys[t][b];totals[j]+=1
    assert min(totals)>0
    print(ds,min(totals),flush=True)
    with ProcessPoolExecutor(6) as ex:
        out=list(ex.map(certify,[(d,weak) for weak in [False,True] for d in range(1,42) if not weak or d not in ds]))
    files=[src,P,P.with_name('swap_wire.py'),prior,probes]
    P.with_suffix('.json').write_text(json.dumps(dict(survivors=ds,positive_counts=totals,tests=out,coordinates='raw zero-based header-inclusive common raw0',hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in files}),indent=1))
if __name__=='__main__':main()
