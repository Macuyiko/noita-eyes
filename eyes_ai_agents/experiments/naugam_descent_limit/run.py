import hashlib,importlib.util,json,random,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
dependency=ROOT/'experiments/naugam_local_basin/run.py'
spec=importlib.util.spec_from_file_location('basin',dependency);basin=importlib.util.module_from_spec(spec);spec.loader.exec_module(basin)
digest=basin.digest;sha=basin.sha

def make_source(rows,seed):
    rng=random.Random(seed);key=rng.sample(range(83),83);children=[{}];paths={}
    for n,row in rows.items():
        node=0;path=[]
        for c in row:
            if c not in children[node]:children[node][c]=len(children);children.append({})
            node=children[node][c];path.append(node)
        paths[n]=path
    heads={}
    for edge in children:
        for node,h in zip(edge.values(),rng.sample(range(41),len(edge))):heads[node]=h
    inputs={n:[heads[node]for node in path]for n,path in paths.items()};payload={}
    for n,word in inputs.items():
        deck=key.copy();out=[]
        for h in word:
            out.append(deck[h]);j=(h+33)%83;deck[h],deck[j]=deck[j],deck[h];deck=deck[-8:]+deck[:-8]
        payload[n]=out
    cuts={n:4*len(row)//5 for n,row in payload.items()}
    coverage=[len({c for row in payload.values()for c in row}),len({c for n,row in payload.items()for c in row[:cuts[n]]}),len({h for n,row in inputs.items()for h in row[:cuts[n]]})]
    assert coverage[0]==83 and coverage[1]>=82 and coverage[2]==41
    return dict(seed=seed,key=key,key_sha256=digest(key),inputs=inputs,payload=payload,cuts=cuts,coverage=coverage)

def main():
    begin=time.monotonic();corpus=ROOT/'data/corpus.json';full=json.loads(corpus.read_bytes())['full'];assert sum(map(len,full.values()))==1036
    sources=[make_source({n:row[1:]for n,row in full.items()},807000+i)for i in range(2)]
    (HERE/'sources.json').write_text(json.dumps(sources,indent=2)+'\n')
    out=dict(corpus_sha256=sha(corpus),code_sha256=sha(Path(__file__)),dependency_sha256=sha(dependency),sources_sha256=sha(HERE/'sources.json'),parameters=[83,33,8,41],trials=[])
    for index,src in enumerate(sources):
        train={n:row[:src['cuts'][n]]for n,row in src['payload'].items()};assert sum(map(len,train.values()))==817
        assert basin.score([src['key']],train)==[0]and basin.literal(src['key'],src['payload'])==src['inputs']
        rng=random.Random(807100+index)
        for kind in ['sixteen','sixteen','random','random']:
            if time.monotonic()-begin>=180:break
            swaps=[]
            if kind=='random':key=rng.sample(range(83),83)
            else:
                slots=rng.sample(range(83),32);swaps=list(zip(slots[::2],slots[1::2]));key=src['key'].copy()
                for a,b in swaps:key[a],key[b]=key[b],key[a]
            value=basin.score([key],train)[0];path=[dict(key=key.copy(),score=value)];stop='budget';last_min=None
            while True:
                if value==0:stop='zero';break
                if time.monotonic()-begin>=180:break
                options=basin.neighbours(key);values=basin.score(options,train);best=min(range(len(values)),key=values.__getitem__)
                last_min=values[best]
                if last_min>=value:stop='local_minimum';break
                key=options[best].tolist();value=last_min;path.append(dict(key=key.copy(),score=value,swap=basin.PAIRS[best].tolist()))
                assert len(path)<=818
            frozen=digest(key);words=basin.literal(key,src['payload'])
            rec=dict(source=index,kind=kind,start_swaps=swaps,path=path,stop=stop,endpoint_key_sha256=frozen,
                final_neighbour_min=last_min if stop=='local_minimum'else None,
                exact_key=key==src['key'],reserve_illegal=sum(h>=41 for n,w in words.items()for h in w[src['cuts'][n]:]),
                source_head_mismatches=sum(a!=b for n,w in words.items()for a,b in zip(w,src['inputs'][n])))
            out['trials'].append(rec);out['seconds']=time.monotonic()-begin
            (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n')
            print(index,kind,'steps',len(path)-1,'score',path[0]['score'],'->',value,stop,'reserve',rec['reserve_illegal'],'exact',rec['exact_key'],flush=True)
    print('DONE',round(time.monotonic()-begin,3),flush=True)
if __name__=='__main__':main()
