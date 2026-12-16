"""Independent literal physics and saved-trial audit; no NumPy/producer import."""
import hashlib,itertools,json,statistics
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
def replay(key,rows):
    out={}
    for name,row in rows.items():
        deck=list(key);heads=[]
        for c in row:
            head=next(i for i,x in enumerate(deck)if x==c);heads.append(head)
            other=(head+33)%83;deck[head],deck[other]=deck[other],deck[head]
            deck=[deck[(i-8)%83]for i in range(83)]
        out[name]=heads
    return out
def bad(words):return sum(h>=41 for row in words.values()for h in row)
def main():
    rec=json.loads((HERE/'result.json').read_bytes());srcpath=ROOT/'experiments/naugam_linked_circle/sources.json'
    sources=json.loads(srcpath.read_bytes());corpus=ROOT/'data/corpus.json'
    assert rec['corpus_sha256']==sha(corpus)and rec['source_file_sha256']==sha(srcpath)
    assert rec['code_sha256']==sha(HERE/'run.py')and sum(map(len,json.loads(corpus.read_bytes())['full'].values()))==1036
    out=[]
    for src,r in zip(sources,rec['sources'],strict=True):
        train={n:row[:src['cuts'][n]]for n,row in src['payload'].items()}
        assert digest(train)==r['train_sha256']and digest(src['key'])==r['key_sha256']
        assert replay(src['key'],src['payload'])==src['inputs']
        for (a,b),expected in zip(itertools.combinations(range(83),2),r['one_swap_scores'],strict=True):
            key=src['key'].copy();key[a],key[b]=key[b],key[a];assert bad(replay(key,train))==expected
        for trial in r['records']:
            path=trial['path'];assert len(path)<=9
            for item in path:assert sorted(item['key'])==list(range(83))and bad(replay(item['key'],train))==item['score']
            for before,after in zip(path,path[1:]):
                a,b=after['swap'];key=before['key'].copy();key[a],key[b]=key[b],key[a]
                assert key==after['key']and after['score']<before['score']
            if trial['start_distance']!='random':
                key=src['key'].copy();slots=[]
                for a,b in trial['start_swaps']:key[a],key[b]=key[b],key[a];slots.extend([a,b])
                assert len(set(slots))==2*trial['start_distance']and key==path[0]['key']
            key=path[-1]['key'];words=replay(key,src['payload'])
            assert digest(key)==trial['key_sha256']and (key==src['key'])==trial['exact_source_key']
            reserve={n:w[src['cuts'][n]:]for n,w in words.items()}
            assert bad(reserve)==trial['reserve_illegal']
            assert sum(a!=b for n,w in words.items()for a,b in zip(w,src['inputs'][n]))==trial['plaintext_head_mismatches']
        groups={str(d):[x for x in r['records']if str(x['start_distance'])==str(d)]for d in [1,2,4,8,16,'random']}
        out.append(dict(seed=src['seed'],one_swap=dict(min=min(r['one_swap_scores']),median=statistics.median(r['one_swap_scores']),max=max(r['one_swap_scores']),zeros=r['one_swap_scores'].count(0)),
            random_score=dict(min=min(r['random_scores']),median=statistics.median(r['random_scores']),max=max(r['random_scores'])),
            exact_recoveries={d:sum(t['exact_source_key']for t in trials)for d,trials in groups.items()},
            final_scores={d:[t['path'][-1]['score']for t in trials]for d,trials in groups.items()}))
    report=dict(status='PASS',result_sha256=sha(HERE/'result.json'),checker_sha256=sha(Path(__file__)),summary=out)
    (HERE/'audit.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
