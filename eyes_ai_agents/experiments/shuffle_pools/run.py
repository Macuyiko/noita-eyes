import hashlib,json,time
from pathlib import Path
from model import digest,enumerate_pools
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,x):
    with p.open('x',encoding='utf-8') as f:json.dump(x,f,indent=2);f.write('\n')
def scope_rows(full,policy,part):
    ranges=[[policy,2*len(row)//3 if part=='prefix' else len(row)] for row in full]
    return [row[a:b] for row,(a,b) in zip(full,ranges)],ranges
def main():
    assert not (OUT/'report.json').exists();OUT.mkdir(exist_ok=True);pre=json.loads((HERE/'preflight.json').read_text());assert pre['status']=='PASS_NECESSITY_ENUMERATION'
    for f,h in pre['code'].items():assert sha(HERE/f)==h
    corpus=ROOT/'data/corpus.json';assert sha(corpus)==pre['corpus_sha256']=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276';d=json.loads(corpus.read_text());full=[d['full'][name] for name in d['names']];controlsfile=ROOT/'experiments/factoradic_walk/results/report.json';controls=json.loads(controlsfile.read_text())['controls'];started=time.monotonic();results=[];actual={}
    save(OUT/'bindings.json',dict(corpus_sha256=sha(corpus),preflight_sha256=sha(HERE/'preflight.json'),controls_source_sha256=sha(controlsfile),code={f:sha(HERE/f) for f in ['PROTOCOL.md','BUDGET_CLARIFICATION.md','LEMMAS.md','model.py','preflight.py','run.py']}))
    def execute(case,rows,policy,part,bijection=None):
        words,ranges=scope_rows(rows,policy,part);r=enumerate_pools(words);r.update(case=case,policy=policy,part=part,ranges=ranges,cells=sum(map(len,words)),raw_full_sha256=digest(rows),pair_prechecks=len(r['universe'])*(len(r['universe'])-1)//2)
        if bijection is not None:r['bijection']=bijection
        path=OUT/f'{case}_h{policy}_{part}.json';save(path,r);record=dict(case=case,policy=policy,part=part,path=path.name,sha256=sha(path),complete=r['complete'],conclusion=r['conclusion'],nodes=r['node_count'],valid_pools=r['valid_pool_count'],dual_fraction=r['dual_fraction'],integer_lower_bound=r['integer_lower_bound'],seconds=r['seconds']);results.append(record)
        print(case,f'h{policy}_{part}',r['conclusion'],'pools',r['valid_pool_count'],'nodes',r['node_count'],'bound',r['dual_fraction'],'seconds',round(r['seconds'],3),flush=True);return r
    for policy in [0,1]:
        for part in ['prefix','full']:actual[policy,part]=execute('actual',full,policy,part)
    unrun=[]
    for control in controls:
        rows=control['rows'];mapping={}
        for a,b in zip(full,rows):
            assert len(a)==len(b)
            for old,new in zip(a,b):
                if old in mapping:assert mapping[old]==new
                mapping[old]=new
        assert set(mapping)==set(range(83)) and set(mapping.values())==set(range(83));bijection=[mapping[c] for c in range(83)]
        for policy in [0,1]:
            for part in ['prefix','full']:
                case=f'control{control["index"]}'
                if actual[policy,part]['complete']:execute(case,rows,policy,part,bijection)
                else:unrun.append(dict(case=case,policy=policy,part=part,reason='ACTUAL_SCOPE_ENUMERATION_INCOMPLETE'))
    save(OUT/'report.json',dict(experiment='N120',bindings_sha256=sha(OUT/'bindings.json'),results=results,unrun_controls=unrun,graphs_run=len(results),seconds=time.monotonic()-started,meaning='Exact conditional shuffle-bag pool-count dual ONLYwhen enumeration complete; invariant controls not statistical evidence; no learned key/plaintext/language/solution.',solution_claim=False));print('N120 terminal',len(results),'graphs',len(unrun),'unrun',flush=True)
if __name__=='__main__':main()
