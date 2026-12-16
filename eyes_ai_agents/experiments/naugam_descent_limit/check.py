"""Independent rotating-deck replay and exhaustive endpoint-neighbour audit."""
import hashlib,itertools,json,random,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
def decode(key,rows):
    out={}
    for n,row in rows.items():
        deck=key.copy();word=[]
        for c in row:
            h=deck.index(c);word.append(h);j=(h+33)%83
            deck[h],deck[j]=deck[j],deck[h];deck=deck[-8:]+deck[:-8]
        out[n]=word
    return out
def bad(words):return sum(h>=41 for w in words.values()for h in w)
def source(full,seed):
    rng=random.Random(seed);key=rng.sample(range(83),83);branches={():{}}
    for row in full.values():
        prefix=()
        for c in row[1:]:
            child=prefix+(c,);branches[prefix][c]=child;branches.setdefault(child,{});prefix=child
    chosen={}
    for children in branches.values():
        for child,h in zip(children.values(),rng.sample(range(41),len(children))):chosen[child]=h
    inputs={};payload={}
    for n,row in full.items():
        prefix=();word=[]
        for c in row[1:]:prefix+=(c,);word.append(chosen[prefix])
        inputs[n]=word;deck=key.copy();ct=[]
        for h in word:
            ct.append(deck[h]);j=(h+33)%83;deck[h],deck[j]=deck[j],deck[h]
            deck=[deck[(i-8)%83]for i in range(83)]
        payload[n]=ct
    return key,inputs,payload
def main():
    begin=time.monotonic();rec=json.loads((HERE/'result.json').read_bytes());sources=json.loads((HERE/'sources.json').read_bytes())
    assert sha(ROOT/'data/corpus.json')==rec['corpus_sha256']and sha(HERE/'sources.json')==rec['sources_sha256']
    assert sha(HERE/'run.py')==rec['code_sha256']and sha(ROOT/'experiments/naugam_local_basin/run.py')==rec['dependency_sha256']
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,full.values()))==1036
    out=[]
    for index,src in enumerate(sources):
        key,inputs,payload=source(full,807000+index)
        assert key==src['key']and inputs==src['inputs']and payload==src['payload']
        assert digest(key)==src['key_sha256']and decode(key,payload)==inputs
        assert src['cuts']=={n:4*len(row)//5 for n,row in payload.items()}
        train={n:row[:src['cuts'][n]]for n,row in payload.items()};rng=random.Random(807100+index)
        trials=[t for t in rec['trials']if t['source']==index]
        for trial in trials:
            path=trial['path'];swaps=[]
            if trial['kind']=='random':start=rng.sample(range(83),83)
            else:
                slots=rng.sample(range(83),32);swaps=[list(p)for p in zip(slots[::2],slots[1::2])];start=key.copy()
                for a,b in swaps:start[a],start[b]=start[b],start[a]
            assert start==path[0]['key']and swaps==trial['start_swaps']
            for step in path:assert sorted(step['key'])==list(range(83))and bad(decode(step['key'],train))==step['score']
            for a,b in zip(path,path[1:]):
                left,right=b['swap'];candidate=a['key'].copy();candidate[left],candidate[right]=candidate[right],candidate[left]
                assert candidate==b['key']and b['score']<a['score']
            endpoint=path[-1]['key'];words=decode(endpoint,payload)
            assert digest(endpoint)==trial['endpoint_key_sha256']and (endpoint==key)==trial['exact_key']
            assert bad({n:w[src['cuts'][n]:]for n,w in words.items()})==trial['reserve_illegal']
            assert sum(a!=b for n,w in words.items()for a,b in zip(w,inputs[n]))==trial['source_head_mismatches']
            if trial['stop']=='local_minimum':
                values=[]
                for a,b in itertools.combinations(range(83),2):
                    candidate=endpoint.copy();candidate[a],candidate[b]=candidate[b],candidate[a]
                    values.append(bad(decode(candidate,train)))
                assert min(values)==trial['final_neighbour_min']>=path[-1]['score']>0
            elif trial['stop']=='zero':assert path[-1]['score']==0
            else:assert trial['stop']=='budget'
            summary=dict(source=index,kind=trial['kind'],steps=len(path)-1,score=path[-1]['score'],stop=trial['stop'],reserve_illegal=trial['reserve_illegal'],exact_key=trial['exact_key'])
            out.append(summary);print(summary,flush=True)
    audit=dict(status='PASS',result_sha256=sha(HERE/'result.json'),checker_sha256=sha(Path(__file__)),seconds=time.monotonic()-begin,trials=out)
    (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n');print('PASS',round(audit['seconds'],3),flush=True)
if __name__=='__main__':main()
