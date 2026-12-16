"""Separate full-deck replay and forward suffix-union liveness audit."""
import hashlib
import json
import random
import re
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
def digest(x): return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def audit_physics(rows,key,heads):
    assert sorted(key)==list(range(83)) and len(rows)==len(heads)==9
    snapshots=[]; count=0
    for row,hh in zip(rows,heads):
        assert len(row)==len(hh)
        pos={c:i for i,c in enumerate(key)}; states=[pos]
        for eye,h in zip(row,hh):
            assert 0<=h<41 and pos[eye]==h
            j=(h+33)%83
            pos={c:((j if x==h else h if x==j else x)+8)%83 for c,x in pos.items()}
            assert len(set(pos.values()))==83
            states.append(pos); count+=1
        snapshots.append(states)
    for panel in [0,1]:
        for start in [24,32]:
            assert snapshots[panel][start+4]=={c:(x+32)%83 for c,x in snapshots[panel][start].items()}
    for depth in [24,28,32,36]: assert snapshots[0][depth]==snapshots[1][depth]
    return count

def independent_graph(rows):
    # Canonical action-history tokens merge the two hypothetical reset exits.
    # Forward suffix unions compute liveness without producer's backwards pass.
    ids={():0}; live={0:set()}; depths={0:0}; transitions=set(); block_count=0
    for panel,row in enumerate(rows):
        token=(); j=0
        while j<len(row):
            v=ids[token]; live[v].update(row[j:])
            reset=panel in [0,1] and j in [24,32]
            item=('reset',) if reset else ('step',row[j])
            nexttoken=(token,item)
            if nexttoken not in ids:
                ids[nexttoken]=len(ids); live[ids[nexttoken]]=set(); depths[ids[nexttoken]]=j+(4 if reset else 1)
            w=ids[nexttoken]
            assert depths[w]==j+(4 if reset else 1)
            transitions.add((v,w,item)); token=nexttoken
            if reset:
                assert len(set(row[j:j+4]))==4
                block_count+=1
            j+=4 if reset else 1
    return dict(nodes=len(ids),edges=len(transitions),live_positions=sum(map(len,live.values())),blocks=block_count,cells=sum(map(len,rows))), sorted((depths[v],len(live[v])) for v in live)

def main():
    result=json.loads((HERE/'result.json').read_bytes())
    for path,h in result['hashes'].items(): assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==h
    corpus=json.loads((ROOT/'data/corpus.json').read_bytes())
    full=[corpus['full'][n] for n in corpus['names']]; assert sum(map(len,full))==1036
    source=json.loads((HERE/'sources.json').read_bytes()); cells=0
    for src in source:
        assert [len(r) for r in src['rows']]==[len(r)-1 for r in full]
        assert len({x for r in src['rows'] for x in r})==83
        assert src['key']==random.Random(src['seed']).sample(range(83),83)
        assert src['key_hash']==digest(src['key']) and src['rows_hash']==digest(src['rows']) and src['inputs_hash']==digest(src['inputs'])
        cells+=audit_physics(src['rows'],src['key'],src['inputs'])
    jobs=[('pinned'+str(i),src['rows'],r,src) for i,(src,r) in enumerate(zip(source,result['pinned']))]
    for i,control in enumerate(result['controls']):
        r=control['result']; truth=source[i]
        assert control['exact_recovery']==(r.get('key')==truth['key'] and r.get('inputs')==truth['inputs'])
        jobs.append(('source'+str(i),truth['rows'],r,None))
    if result['target'] is not None:
        assert len(result['controls'])==2 and all(x['exact_recovery'] for x in result['controls'])
        jobs.append(('actual',[r[1:] for r in full],result['target'],None))
    native=[]
    for name,rows,r,pinned in jobs:
        inp=json.loads((HERE/(name+'.input.json')).read_bytes())
        assert inp['rows']==rows and sum(map(len,rows))==1027
        assert inp['budget']==(15 if pinned else 600 if name=='actual' else 300)
        assert ('pinned_key' in inp)==bool(pinned) and r['pinned']==bool(pinned)
        if pinned: assert inp['pinned_key']==pinned['key']
        assert r['workers']==16 and r['ortools']=='9.15.6755' and r['input_hash']==digest(rows)
        expected,_=independent_graph(rows); assert expected==r['graph']
        receipt=json.loads((HERE/(name+'.receipt.json')).read_bytes())
        assert receipt['returncode']==0 and not receipt['external_guard']
        log=(HERE/(name+'.log')).read_text(); assert 'num_search_workers: 16' in log
        if r.get('physical_replay'):
            assert digest(r['key'])==r['key_hash']
            cells+=audit_physics(rows,r['key'],r['inputs'])
            if pinned: assert r['key']==pinned['key'] and r['inputs']==pinned['inputs']
        native.append(dict(name=name,status=r['status'],search_started=bool(re.search(r'Starting search at [\d.]+s',log)),receipt=receipt))
    audit=dict(status='PASS',physical_cells=cells,independent_liveness_cases=len(jobs),native=native,
        checker_hash=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        result_hash=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest())
    (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n'); print(json.dumps(audit,indent=2))

if __name__=='__main__': main()
