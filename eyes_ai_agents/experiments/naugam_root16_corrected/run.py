import collections
import hashlib
import importlib.util
import json
import subprocess
import sys
import time
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
BASE=ROOT/'experiments/naugam_full_resync_dag/run.py'
spec=importlib.util.spec_from_file_location('unchanged_full_dag',BASE);B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)
def save(name,x):(HERE/name).write_text(json.dumps(x,indent=2)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def worker(name):
    import ortools
    from ortools.sat.python import cp_model
    inp=json.loads((HERE/(name+'.input.json')).read_bytes());start=time.monotonic()
    m,root,heads,g=B.model(inp['rows']);core=str(m.proto)
    freq=collections.Counter(c for row in inp['rows'] for c in row)
    order=sorted(root,key=lambda c:(-freq[c],c));assert set(order)==set(range(83))
    m.add_decision_strategy([root[c] for c in order],cp_model.CHOOSE_MIN_DOMAIN_SIZE,cp_model.SELECT_MIN_VALUE)
    modified=str(m.proto)
    assert modified.split('search_strategy {',1)[0].rstrip()==core.rstrip()
    if 'pinned_key' in inp:
        for c,x in root.items():m.add(x==inp['pinned_key'].index(c))
    assert not m.validate()
    s=cp_model.CpSolver();par=s.parameters;par.num_search_workers=16;par.num_full_subsolvers=16
    par.shared_tree_num_workers=0
    par.max_time_in_seconds=inp['budget'];par.log_search_progress=True;par.log_subsolver_statistics=True
    names=[]
    for j in range(16):
        workername=f'root{j:02}';names.append(workername);par.subsolvers.append(workername)
        sub=type(par)();sub.name=workername;sub.search_branching=cp_model.FIXED_SEARCH
        sub.randomize_search=True;sub.search_random_variable_pool_size=4;sub.random_seed=j
        par.subsolver_params.append(sub)
    (HERE/(name+'.parameters.txt')).write_text(str(par))
    setup=time.monotonic()-start;start=time.monotonic();status=s.solve(m);elapsed=time.monotonic()-start
    result=dict(status=s.status_name(status),setup_seconds=setup,solve_seconds=elapsed,workers=16,ortools=ortools.__version__,
        pinned='pinned_key' in inp,input_hash=B.digest(inp['rows']),core_hash=hashlib.sha256(core.encode()).hexdigest(),
        strategy_order=order,root_variable_ids=[root[c].index for c in order],worker_names=names,
        response=s.response_stats(),model_stats=m.model_stats())
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        key=[None]*83
        for c,x in root.items():key[s.value(x)]=c
        hh=[[s.value(v) for v in row] for row in heads];assert B.replay(inp['rows'],key,hh)
        result.update(key=key,key_hash=B.digest(key),inputs=hh,physical_replay=True)
    save(name+'.json',result)

def call(name,rows,budget,key=None):
    inp=dict(rows=rows,budget=budget)
    if key is not None:inp['pinned_key']=key
    save(name+'.input.json',inp);start=time.monotonic()
    with (HERE/(name+'.log')).open('w')as log:
        proc=subprocess.Popen([sys.executable,'-B',__file__,'worker',name],stdout=log,stderr=subprocess.STDOUT);guard=False
        try:code=proc.wait(timeout=budget+60)
        except subprocess.TimeoutExpired:guard=True;proc.kill();code=proc.wait()
    save(name+'.receipt.json',dict(pid=proc.pid,returncode=code,external_guard=guard,external_seconds=time.monotonic()-start))
    r=json.loads((HERE/(name+'.json')).read_bytes())if(HERE/(name+'.json')).exists()else dict(status='GUARD'if guard else'ERROR')
    print(name,r['status'],round(time.monotonic()-start,3),flush=True);return r

def main():
    corpus=ROOT/'data/corpus.json';c=json.loads(corpus.read_bytes());assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    raw=[c['full'][n]for n in c['names']];assert sum(map(len,raw))==1036
    sp=ROOT/'experiments/naugam_full_resync_dag/sources.json';sources=json.loads(sp.read_bytes())
    pinned=call('pinned0',sources[0]['rows'],15,sources[0]['key']);controls=[];actual=None
    if pinned.get('physical_replay'):
        for j,src in enumerate(sources):
            r=call('source'+str(j),src['rows'],60);exact=r.get('key')==src['key']and r.get('inputs')==src['inputs']
            controls.append(dict(result=r,exact_recovery=exact))
            if not exact:break
        if len(controls)==2 and all(x['exact_recovery']for x in controls):actual=call('actual',[row[1:]for row in raw],600)
    save('result.json',dict(pinned=pinned,controls=controls,target=actual,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in [corpus,sp,BASE,HERE/'PLAN.md',HERE/'run.py']}))

if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='worker':worker(sys.argv[2])
    else:main()
