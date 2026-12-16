import collections
import hashlib
import importlib.util
import json
import re
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def main():
    old=(ROOT/'experiments/naugam_root_portfolio/run.py').read_text()
    new=(HERE/'run.py').read_text()
    assert new.count('    par.shared_tree_num_workers=0\n')==1
    assert new.replace('    par.shared_tree_num_workers=0\n','',1)==old
    r=json.loads((HERE/'result.json').read_bytes())
    for path,h in r['hashes'].items():assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==h
    B=module('unchanged_dag_audit',ROOT/'experiments/naugam_full_resync_dag/run.py')
    C=module('independent_full_replay',ROOT/'experiments/naugam_full_resync_dag/check.py')
    src=json.loads((ROOT/'experiments/naugam_full_resync_dag/sources.json').read_bytes())
    jobs=[('pinned0',r['pinned'])]+[('source'+str(i),x['result'])for i,x in enumerate(r['controls'])]
    if r['target'] is not None:jobs.append(('actual',r['target']))
    for i,x in enumerate(r['controls']):
        assert x['exact_recovery']==(x['result'].get('key')==src[i]['key']and x['result'].get('inputs')==src[i]['inputs'])
    audits=[];physical=0
    for name,result in jobs:
        inp=json.loads((HERE/(name+'.input.json')).read_bytes());assert sum(map(len,inp['rows']))==1027
        assert result['input_hash']==B.digest(inp['rows']) and result['workers']==16 and result['ortools']=='9.15.6755'
        m,root,_,_=B.model(inp['rows']);core=str(m.proto)
        assert hashlib.sha256(core.encode()).hexdigest()==result['core_hash']
        freq=collections.Counter(c for row in inp['rows']for c in row);order=sorted(root,key=lambda c:(-freq[c],c))
        assert result['strategy_order']==order and result['root_variable_ids']==[root[c].index for c in order]
        assert set(result['root_variable_ids'])==set(range(83))
        assert result['pinned']==('pinned_key'in inp)
        assert inp['budget']==(15 if result['pinned'] else 600 if name=='actual'else 60)
        if not result['pinned']:assert set(inp)=={'rows','budget'}
        text=(HERE/(name+'.parameters.txt')).read_text()
        assert 'num_search_workers: 16' in text and 'num_full_subsolvers: 16' in text
        assert 'shared_tree_num_workers: 0' in text
        previous=ROOT/'experiments/naugam_root_portfolio'/(name+'.parameters.txt')
        if previous.exists(): assert text.replace('shared_tree_num_workers: 0\n','')==previous.read_text()
        assert text.count('search_branching: FIXED_SEARCH')==16
        assert text.count('randomize_search: true')==16 and text.count('search_random_variable_pool_size: 4')==16
        log=(HERE/(name+'.log')).read_text();receipt=json.loads((HERE/(name+'.receipt.json')).read_bytes())
        assert receipt['returncode']==0 and not receipt['external_guard']
        search=bool(re.search(r'Starting search at [\d.]+s with 16 workers',log))
        roots={}
        for worker in result['worker_names']:
            # Search-statistics row: booleans, conflicts, branches ...
            match=re.search(r"^\s*'"+worker+r"':\s+([\d']+)\s+([\d']+)\s+([\d']+)",log,re.M)
            if match:roots[worker]=[int(v.replace("'",''))for v in match.groups()]
        if not result['pinned']:
            assert search and len(roots)==16
            assert sum(values[2]>0 for values in roots.values())==16
            assert '16 full problem subsolvers: [root00, root01' in log
            assert "'shared_tree':" not in log and 'shared_tree(' not in log
        if result.get('physical_replay'):
            assert result['key_hash']==B.digest(result['key'])
            physical+=C.audit_physics(inp['rows'],result['key'],result['inputs'])
            if result['pinned']:assert result['key']==inp['pinned_key']
        audits.append(dict(name=name,status=result['status'],search_started=search,root_rows=roots,
            active_root_tasks=sum(values[2]>0 for values in roots.values()),
            intended_all16_root_tasks_met=all(values[2]>0 for values in roots.values()) if not result['pinned'] else None,
            shared_tree_present='shared_tree(6)'in log,receipt=receipt))
    out=dict(status='PASS',single_configuration_change_verified=True,physical_cells=physical,cases=audits,
        result_hash=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
        checker_hash=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))

if __name__=='__main__':main()
