import collections,importlib.util,json,random,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod
scanpath=ROOT/'experiments/naugam_three_cycle_escape/run.py';genpath=ROOT/'experiments/naugam_descent_limit/run.py'
scan=module('scan',scanpath);gen=module('generator',genpath);basin=scan.basin;sha=basin.sha;digest=basin.digest

def fit(start,train,label):
    began=time.monotonic();key=start.copy();value=basin.score([key],train)[0];path=[dict(key=key.copy(),score=value,move='start')];cycles=[];stop='budget';swaps=0
    while True:
        if value==0:stop='zero';break
        if time.monotonic()-began>=120:break
        options=basin.neighbours(key);values=basin.score(options,train);best=min(range(len(values)),key=values.__getitem__)
        if values[best]<value:
            key=options[best].tolist();value=values[best];path.append(dict(key=key.copy(),score=value,move='swap',slots=basin.PAIRS[best].tolist()));swaps+=1;continue
        if len(cycles)>=8:stop='cycle_limit';break
        before=value;hist=collections.Counter();best_score=None;best_index=None;best_key=None;scanned=0;samples=[]
        for lo in range(0,183762,4096):
            if time.monotonic()-began>=120:break
            hi=min(lo+4096,183762);options=scan.batch(key,lo,hi);values=basin.score(options,train);hist.update(values)
            best=min(range(len(values)),key=values.__getitem__)
            if best_score is None or values[best]<best_score:best_score=values[best];best_index=lo+best;best_key=options[best].tolist()
            for j in sorted({0,len(values)//2,len(values)-1}):
                actual=sum(h>=41 for w in basin.literal(options[j].tolist(),train).values()for h in w)
                assert actual==values[j];samples.append([lo+j,actual])
            scanned=hi
        record=dict(initial_key=key.copy(),initial_score=value,scanned=scanned,histogram=dict(sorted(hist.items())),samples=samples,best_score=best_score,best_index=best_index)
        cycles.append(record)
        if scanned!=183762:stop='scan_budget';break
        if best_score>=value:stop='three_cycle_minimum';break
        key=best_key;value=best_score;path.append(dict(key=key.copy(),score=value,move='cycle',cycle_index=best_index))
        print(label,'cycle',len(cycles),before,'->',value,'seconds',round(time.monotonic()-began,2),flush=True)
    return dict(path=path,cycles=cycles,stop=stop,seconds=time.monotonic()-began,swap_count=swaps,endpoint_key_sha256=digest(key))

def main():
    begin=time.monotonic();corpus=ROOT/'data/corpus.json';full=json.loads(corpus.read_bytes())['full'];assert sum(map(len,full.values()))==1036
    sources=[gen.make_source({n:r[1:]for n,r in full.items()},809000+i)for i in range(2)]
    (HERE/'sources.json').write_text(json.dumps(sources,indent=2)+'\n')
    out=dict(corpus_sha256=sha(corpus),sources_sha256=sha(HERE/'sources.json'),code_sha256=sha(Path(__file__)),
        dependencies={str(p.relative_to(ROOT)):sha(p)for p in [scanpath,genpath,ROOT/'experiments/naugam_local_basin/run.py']},parameters=[83,33,8,41],trials=[])
    for index,src in enumerate(sources):
        train={n:r[:src['cuts'][n]]for n,r in src['payload'].items()};assert sum(map(len,train.values()))==817
        assert basin.score([src['key']],train)==[0]and basin.literal(src['key'],src['payload'])==src['inputs']
        rng=random.Random(809100+index);uniform=rng.sample(range(83),83);slots=rng.sample(range(83),32);near=src['key'].copy();pairs=list(zip(slots[::2],slots[1::2]))
        for a,b in pairs:near[a],near[b]=near[b],near[a]
        for kind,start in [('random',uniform),('sixteen',near)]:
            rec=fit(start,train,f'{index}:{kind}');key=rec['path'][-1]['key'];words=basin.literal(key,src['payload'])
            rec.update(source=index,kind=kind,start_swaps=pairs if kind=='sixteen'else[],exact_key=key==src['key'],
                reserve_illegal=sum(h>=41 for n,w in words.items()for h in w[src['cuts'][n]:]),
                source_head_mismatches=sum(a!=b for n,w in words.items()for a,b in zip(w,src['inputs'][n])))
            out['trials'].append(rec);out['seconds']=time.monotonic()-begin
            (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n')
            print('END',index,kind,rec['stop'],'score',rec['path'][-1]['score'],'reserve',rec['reserve_illegal'],'exact',rec['exact_key'],flush=True)
    print('DONE',round(time.monotonic()-begin,3),flush=True)
if __name__=='__main__':main()
