from collections import Counter,deque
import hashlib,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]

def verify_key(rows,key,codes=None):
    read=key['readout'];moves=key['permutations'];assert len(read)==5 and len(moves)==37
    assert all(len(row)==len(set(row))==37 and all(0<=x<83 for x in row) for row in read)
    assert all(sorted(p)==list(range(5)) for p in moves)
    assert all(read[s][p]!=read[moves[p][s]][q] for s in range(5) for p in range(37) for q in range(37))
    inverse=[[p.index(s) for s in range(5)] for p in moves];count=0
    for name,row in rows.items():
        state=0;decoded=[];path=[state]
        for c in row:
            options=[p for p in range(37) if read[state][p]==c];assert len(options)==1
            p=options[0];decoded.append(p);state=moves[p][state];path.append(state)
        if codes is not None:assert decoded==codes[name]
        for i in range(len(row)-1,-1,-1):
            state=inverse[decoded[i]][state];assert state==path[i] and read[state][decoded[i]]==row[i]
        assert state==0;count+=len(row)
    return count

def verify_coverage(old,new):
    assert old['key']==new['key'];key=new['key'];read=key['readout'];moves=key['permutations']
    unseen=set(range(83));changed=0;covered_at=None
    for name,seq in new['codes'].items():
        state=0
        for i,p in enumerate(seq):
            if unseen:
                targets={s for s in range(5) if set(read[s])&unseen}
                distance={s:0 for s in targets};queue=deque(targets)
                while queue:
                    t=queue.popleft()
                    for s in range(5):
                        if s not in distance and t in [move[s] for move in moves]:distance[s]=distance[t]+1;queue.append(s)
                assert state in distance
                if distance[state]==0:expected=next(q for q in range(37) if read[state][q] in unseen)
                else:expected=next(q for q in range(37) if distance[moves[q][state]]==distance[state]-1)
            else:expected=old['codes'][name][i]
            assert p==expected
            c=read[state][p];assert c==new['full'][name][i]
            unseen.discard(c);changed+=p!=old['codes'][name][i];state=moves[p][state]
            if not unseen and covered_at is None:covered_at=[name,i+1]
    assert not unseen and changed==new['changed_inputs'] and covered_at==new['coverage_completed_raw_end']

def main():
    original=json.loads((HERE/'inputs.json').read_bytes());inputs=json.loads((HERE/'covered_inputs.json').read_bytes())
    assert set(range(83))-{c for row in original['source0']['full'].values() for c in row}=={24}
    assert {c for row in original['source1']['full'].values() for c in row}==set(range(83))
    for name in ['source0','source1']:
        assert verify_key(original[name]['full'],original[name]['key'],original[name]['codes'])==1036
        assert verify_key(inputs[name]['full'],inputs[name]['key'],inputs[name]['codes'])==1036
        verify_coverage(original[name],inputs[name])
        assert {c for row in inputs[name]['full'].values() for c in row}==set(range(83))
    corpus=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    assert corpus==inputs['actual']['full']==original['actual']['full'] and sum(map(len,corpus.values()))==1036
    control=json.loads((ROOT/'experiments/anchor_conditioned_isomorphs/controls.json').read_bytes())[0]
    assert control['seed']==759000 and inputs['control']['full']==control['full']==original['control']['full']
    for name,row in corpus.items():
        c=inputs['control']['full'][name];assert Counter(row)==Counter(c) and Counter(zip(row,row[1:]))==Counter(zip(c,c[1:]))
        assert row[:4]==c[:4] and row[-1]==c[-1]
    result=json.loads((HERE/'result.json').read_bytes())
    for p,h in result['hashes'].items():assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h,p
    receipts=[]
    for rec in result['records']:
        name=rec['name'];log=(HERE/(name+'.log')).read_text()
        assert 'num_search_workers: 16' in log and 'max_time_in_seconds: 120' in log
        started=re.search(r'Starting search at ([0-9.]+)s with 16 workers',log);assert started
        assert 'status: '+rec['status'] in log
        assert 'solution_hint' not in (HERE/(name+'.pbtxt')).read_text()
        if rec['status'] in ['OPTIMAL','FEASIBLE']:
            assert verify_key(inputs[name]['full'],rec['key'],rec['codes'])==1036
            edges=rec['edges'];assert len(edges)==185 and len({(s,c) for s,c,t in edges})==185
            for s in range(5):assert sum(x==s for x,c,t in edges)==sum(t==s for x,c,t in edges)==37
            for s,c,t in edges:
                p=rec['key']['readout'][s].index(c);assert rec['key']['permutations'][p][s]==t
            for label,a,s,e,b,t in [('H3','E4',68,102,'W4',71),('H5','W1',29,57,'E2',34)]:
                left,right=rec['codes'][a][s:e],rec['codes'][b][t:t+e-s]
                assert rec['frozen_input_alignment'][label]==dict(equal_cells=sum(x==y for x,y in zip(left,right)),length=e-s,whole_word_equal=left==right)
        receipts.append(dict(name=name,status=rec['status'],seconds=rec['elapsed'],search_started_seconds=float(started[1]),branches=rec['branches'],conflicts=rec['conflicts']))
    names={x['name'] for x in result['records']}
    if names&{'actual','control'}:assert all(next(r for r in result['records'] if r['name']==name)['status'] in ['OPTIMAL','FEASIBLE'] for name in ['source0','source1'])
    out=dict(status='PASS',receipts=receipts,actual_fitted='actual' in names,
             native_infeasibility_independently_certified=False,
             result_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),checker_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))

if __name__=='__main__':main()
