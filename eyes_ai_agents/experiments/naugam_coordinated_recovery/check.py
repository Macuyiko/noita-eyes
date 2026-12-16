import hashlib,importlib.util,itertools,json,random,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod
independent_path=ROOT/'experiments/naugam_descent_limit/check.py';ind=module('independent',independent_path)
triples=list(itertools.combinations(range(83),3))
def cycle(key,index):
    a,b,c=triples[index//2];out=key.copy()
    if index%2==0:out[a],out[b],out[c]=key[c],key[a],key[b]
    else:out[a],out[b],out[c]=key[b],key[c],key[a]
    return out
def score(key,rows):return ind.bad(ind.decode(key,rows))
def main():
    begin=time.monotonic();rec=json.loads((HERE/'result.json').read_bytes());sources=json.loads((HERE/'sources.json').read_bytes())
    corpus=ROOT/'data/corpus.json';assert sha(corpus)==rec['corpus_sha256']and sha(HERE/'sources.json')==rec['sources_sha256']
    assert sha(HERE/'run.py')==rec['code_sha256']
    for path,h in rec['dependencies'].items():assert sha(ROOT/path)==h
    full=json.loads(corpus.read_bytes())['full'];assert sum(map(len,full.values()))==1036
    out=[]
    for index,src in enumerate(sources):
        key,inputs,payload=ind.source(full,809000+index)
        assert key==src['key']and inputs==src['inputs']and payload==src['payload']and digest(key)==src['key_sha256']
        assert ind.decode(key,payload)==inputs and src['cuts']=={n:4*len(row)//5 for n,row in payload.items()}
        train={n:r[:src['cuts'][n]]for n,r in payload.items()};rng=random.Random(809100+index)
        uniform=rng.sample(range(83),83);slots=rng.sample(range(83),32);pairs=[list(p)for p in zip(slots[::2],slots[1::2])];near=key.copy()
        for a,b in pairs:near[a],near[b]=near[b],near[a]
        for trial in [t for t in rec['trials']if t['source']==index]:
            path=trial['path'];assert path[0]['key']==(uniform if trial['kind']=='random'else near)
            assert trial['start_swaps']==([]if trial['kind']=='random'else pairs)
            for step in path:assert sorted(step['key'])==list(range(83))and score(step['key'],train)==step['score']
            cycles=[]
            for a,b in zip(path,path[1:]):
                if b['move']=='swap':
                    candidate=a['key'].copy();i,j=b['slots'];candidate[i],candidate[j]=candidate[j],candidate[i]
                else:
                    assert b['move']=='cycle';candidate=cycle(a['key'],b['cycle_index']);cycles.append((a,b))
                assert candidate==b['key']and b['score']<a['score']
            applied=0
            for scan in trial['cycles']:
                initial=scan['initial_key'];assert score(initial,train)==scan['initial_score']
                assert sum(scan['histogram'].values())==scan['scanned']<=183762
                assert min(map(int,scan['histogram']))==scan['best_score']
                assert score(cycle(initial,scan['best_index']),train)==scan['best_score']
                for candidate,value in scan['samples']:assert score(cycle(initial,candidate),train)==value
                if scan['scanned']==183762 and scan['best_score']<scan['initial_score']:
                    a,b=cycles[applied];assert a['key']==initial and b['cycle_index']==scan['best_index']and b['score']==scan['best_score'];applied+=1
                else:assert initial==path[-1]['key']
            assert applied==len(cycles)<=8
            endpoint=path[-1]['key'];assert digest(endpoint)==trial['endpoint_key_sha256']
            if trial['stop']in ['cycle_limit','three_cycle_minimum']:
                assert path[-1]['score']>0
                for a,b in itertools.combinations(range(83),2):
                    candidate=endpoint.copy();candidate[a],candidate[b]=candidate[b],candidate[a]
                    assert score(candidate,train)>=path[-1]['score']
                if trial['stop']=='cycle_limit':assert len(cycles)==8
                else:assert trial['cycles'][-1]['scanned']==183762 and trial['cycles'][-1]['best_score']>=path[-1]['score']
            elif trial['stop']=='zero':assert path[-1]['score']==0
            else:assert trial['stop']in ['budget','scan_budget']
            words=ind.decode(endpoint,payload)
            assert sum(h>=41 for n,w in words.items()for h in w[src['cuts'][n]:])==trial['reserve_illegal']
            assert (endpoint==key)==trial['exact_key']
            assert sum(a!=b for n,w in words.items()for a,b in zip(w,inputs[n]))==trial['source_head_mismatches']
            summary=dict(source=index,kind=trial['kind'],accepted_cycles=len(cycles),stop=trial['stop'],score=path[-1]['score'],
                reserve_illegal=trial['reserve_illegal'],exact_key=trial['exact_key'],scanned=sum(s['scanned']for s in trial['cycles']))
            out.append(summary);print(summary,flush=True)
    audit=dict(status='PASS',result_sha256=sha(HERE/'result.json'),checker_sha256=sha(Path(__file__)),
        independent_physics_sha256=sha(independent_path),trials=out,seconds=time.monotonic()-begin)
    (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n');print('PASS',round(audit['seconds'],3),flush=True)
if __name__=='__main__':main()
