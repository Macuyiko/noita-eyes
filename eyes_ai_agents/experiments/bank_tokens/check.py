"""N84 independent inverse ownership/positions and literal-set rank audit."""
import gzip
import hashlib
import itertools
import json
import random
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def inverse_ownership(row,H,n):
    tokens=[c for c in range(n) if c!=H];cards=list(tokens);top=H;events=[]
    for c in row:
        if c==top:events.append(None);continue
        at=cards.index(c);events.append(tokens[at]);cards[at]=top;top=c
    return events


def physical(deck,k,row):
    p={c:i for i,c in enumerate(deck)};slots=[]
    for c in row:
        selected=p[c];slots.append(selected)
        for x,q in list(p.items()):
            if x==c:p[x]=k
            elif selected<k and selected<q<=k:p[x]=q-1
            elif selected>k and k<=q<selected:p[x]=q+1
    return slots


def check_trace(deck,k,row,events,patterns=None,slots=None):
    expected=inverse_ownership(row,deck[k],len(deck));assert events==expected
    initial={c:i for i,c in enumerate(deck)};wanted=[];rebuilt=[]
    for t,b in enumerate(events):
        if b is None:wanted.append(k);rebuilt.append({'token':None});continue
        previous=[u for u,x in enumerate(events[:t]) if x==b]
        first=not previous
        values=set(events[:t] if first else events[previous[-1]+1:t]);values.discard(None)
        mask=sum(1<<x for x in values)
        rebuilt.append({'token':b,'first':first,'mask':mask,'distinct':len(values)})
        left=initial[b]<k
        same=lambda x:(initial[x]<k)==left
        if first:
            radius=abs(initial[b]-k)+sum(same(x) and abs(initial[x]-k)>abs(initial[b]-k) for x in values)
        else:radius=1+sum(same(x) for x in values)
        wanted.append(k-radius if left else k+radius)
    assert wanted==physical(deck,k,row)
    if patterns is not None:assert patterns==rebuilt
    if slots is not None:assert slots==wanted
    return wanted


def main():
    out=HERE/'results';index=json.loads((out/'index.json').read_text())
    for p,h in index['code_hashes'].items():assert sha(HERE/p)==h
    assert sha(out/'details.json.gz')==index['details_sha256']
    detail=json.loads(gzip.decompress((out/'details.json.gz').read_bytes()))
    assert sha(ROOT/'data/corpus.json')==index['corpus_sha256']
    assert sum(map(len,json.loads((ROOT/'data/corpus.json').read_text())['full'].values()))==1036
    cases=0;identities=0;cohorts={}
    for deck in itertools.permutations(range(4)):
        for k in range(4):
            for row in itertools.product(range(4),repeat=5):
                events=inverse_ownership(row,deck[k],4)
                check_trace(deck,k,row,events)
                assert cohorts.setdefault((deck[k],row),events)==events
                cases+=1;identities+=events.count(None)
    assert cases==index['exhaustive_key_streams']==98304
    assert cases*5==index['exhaustive_cells']==491520
    assert identities==index['identity_events']==122880 and len(cohorts)==index['fixed_H_cohorts']==4096
    assert [p['index'] for p in detail['full_supplied_keys']]==list(range(8))
    fullcells=0
    for p in detail['full_supplied_keys']:
        path=ROOT/p['source'];assert sha(path)==p['source_sha256']
        c=json.loads(path.read_text());assert digest(c['key'])==p['key_sha256']==c['key_sha256']
        assert digest(c['rows'])==p['raw_sha256']==c['raw_sha256']
        for row,saved,expected in zip(c['rows'],p['records'],c['slots']):
            check_trace(c['key']['deck'],c['key']['depth'],row,saved['events'],saved['patterns'],saved['slots'])
            assert saved['slots']==expected;fullcells+=len(row)
    assert fullcells==index['full_supplied_cells']==8288
    base=json.loads((ROOT/detail['full_supplied_keys'][0]['source']).read_text());conjugatecells=0
    for c in detail['conjugations']:
        i=c['index'];number=int.from_bytes(hashlib.sha256(f'N84|20261030|rename|{i}'.encode()).digest()[:8],'big')
        p=random.Random(number).sample(range(83),83);assert p==c['permutation'] and digest(p)==c['key_sha256']
        deck=[p[x] for x in base['key']['deck']];rows=[[p[x] for x in row] for row in base['rows']]
        for row,saved,want in zip(rows,c['records'],base['slots']):
            check_trace(deck,base['key']['depth'],row,saved['events'],saved['patterns'],want);conjugatecells+=len(row)
    assert conjugatecells==index['conjugation_cells']==16576
    sample=detail['full_supplied_keys'][0]['records'][0]['events']
    row=base['rows'][0];deck=base['key']['deck'];k=base['key']['depth']
    check_trace(deck,k,row,sample)
    for invalid in [deck[k],None]:
        bad=list(sample);bad[0]=invalid
        try:check_trace(deck,k,row,bad)
        except AssertionError:pass
        else:raise AssertionError('damaged real token event accepted')
    assert index['native_calls']==index['actual_key_fits']==0 and index['solution_claim'] is False
    report={'status':'PASS','checker_sha256':sha(__file__),'index_sha256':sha(out/'index.json'),
            'exhaustive_key_streams':cases,'exhaustive_cells':cases*5,'fixed_H_cohorts':len(cohorts),
            'identity_events':identities,'full_supplied_cells':fullcells,'conjugation_cells':conjugatecells,
            'real_trace_negatives':2,'native_calls':0,'actual_key_fits':0,'solution_claim':False,
            'scope':'Exact model-conditional token/side-rank factorization; supplied-key mechanics, not H/bank/order/meaning recovery. Same-agent independent code.'}
    with (out/'audit.json').open('x',encoding='utf-8') as f:json.dump(report,f,indent=2)
    print(json.dumps(report,sort_keys=True))


if __name__=='__main__':main()
