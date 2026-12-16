"""Independent inverse-position orbit and exact inactive-card ambiguity audit."""
import collections
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def step(state,p,k):
    card=state.index(p)
    new=tuple(k if b==card else q-1 if p<q<=k else q+1 if k<=q<p else q for b,q in enumerate(state))
    return card,new
def physical(deck,k,rows):
    answer=[]
    for row in rows:
        state=tuple(deck.index(b) for b in range(len(deck)));slots=[]
        for c in row:
            p=state[c];emitted,state=step(state,p,k);assert emitted==c;slots.append(p)
        answer.append(slots)
    return answer
def tiny(case):
    n=case['n'];k=case['k'];S=case['S'];origin=tuple(range(n));seen={origin};queue=collections.deque([origin]);emissions=set()
    lo=min(S+[k]);hi=max(S+[k])+1
    while queue:
        state=queue.popleft()
        assert all(state[b]==b for b in range(n) if not lo<=b<hi)
        for p in S:
            c,new=step(state,p,k);emissions.add(c)
            if new not in seen:seen.add(new);queue.append(new)
    decks=[]
    for state in seen:
        d=[None]*n
        for b,p in enumerate(state):d[p]=b
        decks.append(tuple(d))
    digest=hashlib.sha256(json.dumps(sorted(decks),separators=(',',':')).encode()).hexdigest()
    assert digest==case['orbit_sha256'] and len(seen)==case['orbit_size'] and sorted(emissions)==case['reachable']==(list(range(lo,hi)) if S else [])
    for label,word in case['emission_words'].items():
        state=origin
        for p in word:assert p in S;c,state=step(state,p,k)
        assert c==int(label)
    assert set(map(int,case['emission_words']))==emissions
    return len(seen)

def main():
    report=read(OUT/'report.json');ambiguity=read(OUT/'ambiguity.json')
    for f,h in report['hashes'].items():assert sha(HERE/f)==h
    assert sha(OUT/'report.json')==ambiguity['report_sha256'] and sha(HERE/'ambiguity.py')==ambiguity['script_sha256']
    expected={(n,k,mask) for n in range(1,7) for k in range(n) for mask in range(1<<n)}
    actual={(c['n'],c['k'],sum(1<<p for p in c['S'])) for c in report['tiny']};assert actual==expected and len(report['tiny'])==642
    states=sum(tiny(c) for c in report['tiny']);assert states==110622
    corpus=ROOT/'data/corpus.json';assert sha(corpus)==report['corpus_sha256']=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    full=read(corpus)['full'];assert sum(map(len,full.values()))==1036
    for name,(a,b) in {'full':(0,None),'body':(1,None),'fullprefix':(0,-10),'bodyprefix':(1,-10)}.items():
        assert report['actual_coverage'][name]==dict(cells=sum(len(row[a:b]) for row in full.values()),seen=sorted({c for row in full.values() for c in row[a:b]}))
        assert len(report['actual_coverage'][name]['seen'])==83
    prior=ROOT/'experiments/bank_inference/results';assert sha(prior/'index.json')==report['source_index_sha256']
    records=[]
    for case,witness in zip(report['cases'],ambiguity['records']):
        name=case['case'];assert witness['case']==name;path=prior/name/'source.json';source=read(path);key=source['key'];d=key['deck'];k=key['depth'];S=key['active'];lo=min(S+[k]);hi=max(S+[k])+1
        assert sha(path)==case['source_sha256']==witness['source_sha256'] and key['depth'] not in S
        keyhash=hashlib.sha256(json.dumps(key,sort_keys=True,separators=(',',':')).encode()).hexdigest();assert keyhash==case['key_sha256']==witness['original_key_sha256']
        reachable=set(d[lo:hi]);allseen={v for row in source['rows'] for v in row};train={v for row in source['rows'] for v in row[:-10]}
        assert train<=allseen<=reachable and sorted(reachable)==case['reachable'] and case['span']==[lo,hi] and len(reachable)==case['maximum_alphabet']
        assert sorted(allseen)==case['full_seen'] and sorted(train)==case['train_seen'] and sorted(set(range(83))-reachable)==case['structurally_unreachable']
        assert sorted(reachable-allseen)==case['reachable_not_seen_full'] and sorted(reachable-train)==case['reachable_not_seen_train']
        assert physical(d,k,source['rows'])==source['slots']
        alt=witness['alternate_key'];delta=witness['delta'];moved=witness['moved_unreachable_card']
        assert moved not in reachable and delta in (-1,1) and alt['depth']==k+delta and alt['active']==[p+delta for p in S]
        expecteddeck=([d[-1]]+d[:-1]) if delta==1 else (d[1:]+[d[0]])
        assert alt['deck']==expecteddeck and alt['deck'][alt['depth']]==d[k] and 0<=min(alt['active'])<=max(alt['active'])<83
        assert hashlib.sha256(json.dumps(alt,sort_keys=True,separators=(',',':')).encode()).hexdigest()==witness['alternate_key_sha256']
        assert physical(alt['deck'],alt['depth'],source['rows'])==witness['full_shifted_slots']==[[p+delta for p in row] for row in source['slots']]
        assert all(p in alt['active'] for row in witness['full_shifted_slots'] for p in row)
        trueleft=set(d[:k]);other=set(range(83))-{d[k]}-trueleft;assert set(alt['deck'][:alt['depth']]) not in [trueleft,other]
        records.append(dict(case=name,maximum_alphabet=len(reachable),full_seen=len(allseen),train_seen=len(train),unreachable=len(set(range(83))-reachable),delta=delta))
    assert len(records)==8
    # Mutate an actual tiny artifact; no synthetic assert-only validator.
    c=dict(report['tiny'][-1]);c['orbit_size']+=1
    try:tiny(c)
    except AssertionError:pass
    else:raise AssertionError('damaged orbit accepted')
    result=dict(status='PASS',checker_sha256=sha(__file__),report_sha256=sha(OUT/'report.json'),ambiguity_sha256=sha(OUT/'ambiguity.json'),
        tiny_cases=642,exact_orbit_states=states,supplied_key_cells=8*1036,records=records,damaged_orbit_rejected=True,
        consequence='All83observed raw labels in each actual view force full active+insertion span IFshared fixed-insertion model. At interior insertion both endpoint selectors active; at endpoint insertion opposite endpoint active.',
        limitation='Exact model-conditional mechanics/known-key ambiguity, not recovery or authenticated Noita construction; private fixed generation seed excluded from unknown-key ambiguity statement.')
    with (OUT/'audit.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2)
    print(json.dumps(result))
if __name__=='__main__':main()
