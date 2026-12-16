import collections
import hashlib
import json
from pathlib import Path
import time

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,x):
    with p.open('x',encoding='utf-8') as f:json.dump(x,f,indent=2)
def digest(states):return hashlib.sha256(json.dumps(sorted(states),separators=(',',':')).encode()).hexdigest()

def main():
    start=time.monotonic();OUT.mkdir();tiny=[]
    for n in range(1,7):
        for k in range(n):
            for bits in range(1<<n):
                assert time.monotonic()-start<120
                S=[p for p in range(n) if bits>>p&1];origin=tuple(range(n));words={origin:[]};queue=collections.deque([origin]);witness={}
                while queue:
                    state=queue.popleft()
                    for p in S:
                        card=state[p];witness.setdefault(str(card),words[state]+[p]);d=list(state);d.pop(p);d.insert(k,card);new=tuple(d)
                        if new not in words:words[new]=words[state]+[p];queue.append(new)
                expected=list(range(min(S+[k]),max(S+[k])+1)) if S else []
                assert sorted(map(int,witness))==expected
                tiny.append(dict(n=n,k=k,S=S,reachable=expected,orbit_size=len(words),orbit_sha256=digest(words),emission_words=witness))
    assert len(tiny)==642
    sources=ROOT/'experiments/bank_inference/results';index=json.loads((sources/'index.json').read_text());cases=[]
    for name in index['result_hashes']:
        p=sources/name/'source.json';source=json.loads(p.read_text());key=source['key'];S=key['active'];k=key['depth'];lo=min(S+[k]);hi=max(S+[k])+1
        reachable=set(key['deck'][lo:hi]);full={c for row in source['rows'] for c in row};train={c for row in source['rows'] for c in row[:-10]}
        assert train<=full<=reachable
        cases.append(dict(case=name,source_sha256=sha(p),key_sha256=source['key_sha256'],span=[lo,hi],maximum_alphabet=len(reachable),
            reachable=sorted(reachable),full_seen=sorted(full),train_seen=sorted(train),structurally_unreachable=sorted(set(range(83))-reachable),
            reachable_not_seen_full=sorted(reachable-full),reachable_not_seen_train=sorted(reachable-train)))
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    full=json.loads(corpus.read_text())['full'];assert sum(map(len,full.values()))==1036;coverage={}
    for view,(a,b) in {'full':(0,None),'body':(1,None),'fullprefix':(0,-10),'bodyprefix':(1,-10)}.items():
        seen={c for row in full.values() for c in row[a:b]};coverage[view]=dict(cells=sum(len(row[a:b]) for row in full.values()),seen=sorted(seen))
    report=dict(experiment='N92',tiny=tiny,cases=cases,actual_coverage=coverage,elapsed=time.monotonic()-start,source_index_sha256=sha(sources/'index.json'),
        corpus_sha256=sha(corpus),hashes={f:sha(HERE/f) for f in ['PROTOCOL.md','run.py']},key_fits=0,solution_claim=False)
    save(OUT/'report.json',report)
    print('N92tiny',len(tiny),'orbitstates',sum(c['orbit_size'] for c in tiny),'seconds',report['elapsed'])
    print('plants',[(c['case'],c['maximum_alphabet'],len(c['full_seen']),len(c['train_seen'])) for c in cases])
    print('actual',[(v,c['cells'],len(c['seen'])) for v,c in coverage.items()])
if __name__=='__main__':main()
