import collections,importlib.util,itertools,json,time
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
dep=ROOT/'experiments/naugam_local_basin/run.py';spec=importlib.util.spec_from_file_location('basin',dep)
basin=importlib.util.module_from_spec(spec);spec.loader.exec_module(basin)
sha,digest=basin.sha,basin.digest
TRIPLES=list(itertools.combinations(range(83),3))

def batch(key,lo,hi):
    result=np.tile(key,(hi-lo,1))
    for j,index in enumerate(range(lo,hi)):
        a,b,c=TRIPLES[index//2]
        result[j,[a,b,c]]=np.asarray(key)[[c,a,b]if index%2==0 else[b,c,a]]
    return result

def main():
    begin=time.monotonic();source_path=ROOT/'experiments/naugam_descent_limit/sources.json';prior_path=ROOT/'experiments/naugam_descent_limit/result.json'
    sources=json.loads(source_path.read_bytes());prior=json.loads(prior_path.read_bytes());corpus=ROOT/'data/corpus.json'
    assert sum(map(len,json.loads(corpus.read_bytes())['full'].values()))==1036
    result=dict(corpus_sha256=sha(corpus),sources_sha256=sha(source_path),prior_sha256=sha(prior_path),
        dependency_sha256=sha(dep),code_sha256=sha(Path(__file__)),parameter=[83,33,8,41],trials=[])
    for index,old in enumerate(prior['trials']):
        if old['stop']!='local_minimum':continue
        if time.monotonic()-begin>=180:break
        src=sources[old['source']];rows=src['payload'];train={n:r[:src['cuts'][n]]for n,r in rows.items()}
        key=old['path'][-1]['key'];initial=old['path'][-1]['score'];hist=collections.Counter();best_score=None;best_index=None;best=None;scanned=0
        samples=[]
        for lo in range(0,2*len(TRIPLES),4096):
            if time.monotonic()-begin>=180:break
            hi=min(lo+4096,2*len(TRIPLES));keys=batch(key,lo,hi);values=basin.score(keys,train)
            hist.update(values);winner=min(range(len(values)),key=values.__getitem__)
            if best_score is None or values[winner]<best_score:best_score=values[winner];best_index=lo+winner;best=keys[winner].tolist()
            # fixed before results: first/middle/last candidate of every batch
            for j in sorted({0,len(values)//2,len(values)-1}):
                value=sum(h>=41 for w in basin.literal(keys[j].tolist(),train).values()for h in w)
                assert value==values[j];samples.append([lo+j,value])
            scanned=hi
        rec=dict(prior_trial=index,source=old['source'],kind=old['kind'],initial_key_sha256=digest(key),initial_score=initial,
            scanned=scanned,complete=scanned==2*len(TRIPLES),histogram=dict(sorted(hist.items())),best_score=best_score,best_index=best_index,
            best_key=best,samples=samples,improving=sum(count for val,count in hist.items()if val<initial),path=[],stop='scan_budget')
        if rec['complete']:
            if best_score>=initial:rec['stop']='no_improving_cycle'
            else:
                key=best.copy();value=best_score;rec['path']=[dict(key=key.copy(),score=value)]
                while True:
                    if value==0:rec['stop']='zero';break
                    if time.monotonic()-begin>=180:rec['stop']='descent_budget';break
                    options=basin.neighbours(key);scores=basin.score(options,train);chosen=min(range(len(scores)),key=scores.__getitem__)
                    if scores[chosen]>=value:rec['stop']='local_minimum';rec['endpoint_neighbour_min']=scores[chosen];break
                    key=options[chosen].tolist();value=scores[chosen];rec['path'].append(dict(key=key.copy(),score=value,swap=basin.PAIRS[chosen].tolist()))
                rec['endpoint_key_sha256']=digest(key);words=basin.literal(key,rows)
                rec.update(exact_key=key==src['key'],reserve_illegal=sum(h>=41 for n,w in words.items()for h in w[src['cuts'][n]:]),
                    source_head_mismatches=sum(a!=b for n,w in words.items()for a,b in zip(w,src['inputs'][n])))
        result['trials'].append(rec);result['seconds']=time.monotonic()-begin
        (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')
        print(index,old['kind'],'scan',scanned,'score',initial,'cycle',best_score,'improving',rec['improving'],'stop',rec['stop'],
            'endpoint',rec['path'][-1]['score']if rec['path']else None,'exact',rec.get('exact_key'),flush=True)
    print('DONE',round(time.monotonic()-begin,3),flush=True)
if __name__=='__main__':main()
