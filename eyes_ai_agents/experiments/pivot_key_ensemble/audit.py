import hashlib
import importlib.util
import itertools
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
PHYSICAL=ROOT/'experiments/pivot_order_recovery/audit.py'
AFFINE=ROOT/'experiments/pivot_affine_chart/audit.py'


def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    out=importlib.util.module_from_spec(spec);spec.loader.exec_module(out);return out


A=module(PHYSICAL,'independent_source_replay');B=module(AFFINE,'independent_affine_replay')
TRAIN=[0,1,2,6,7,8];RESERVE=[3,4,5]
PAIRS=list(itertools.combinations(range(13),2));HEADS=list(itertools.combinations(range(1,13),2))


def decode(rows,labels,deck):
    inv={x:i for i,x in enumerate(labels)};out=[]
    for row in rows:
        pos=[deck.index(c) for c in range(13)];ops=[]
        for eye in row:
            v=inv[eye]
            if v>=78:
                ops.append(66+v-78);continue
            a,b=PAIRS[v];i,j=sorted((pos[a],pos[b]))
            if i==0:
                return None
            left=pos.index(i);right=pos.index(j);pivot=pos.index(0)
            ops.append(HEADS.index((i,j)));pos[left]=0;pos[right]=i;pos[pivot]=j
        out.append(ops)
    return out


def common(decodes):
    if not decodes:
        return None
    out=[]
    for panel in range(len(decodes[0])):
        row=[]
        for t in range(len(decodes[0][panel])):
            values={d[panel][t] for d in decodes}
            row.append(next(iter(values)) if len(values)==1 else None)
        out.append(row)
    return out


def enumeration(r):
    assert A.digest(r['decks'])==r['freeze_sha256']
    assert len({tuple(x) for x in r['decks']})==len(r['decks'])
    witnesses=[s for s in r['solves'] if s['status'] in ('OPTIMAL','FEASIBLE')]
    assert len(witnesses)==len(r['decks'])
    assert r['complete']==bool(r['solves'] and r['solves'][-1]['status']=='INFEASIBLE')


def main():
    d=json.loads((HERE/'result.json').read_bytes())
    for name,h in d['hashes'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==h
    tiny_decks=0
    for c in d['tiny']:
        expected=set()
        for deck in itertools.permutations(range(c['n'])):
            tiny_decks+=1
            if A.replay(deck,c['rows']) is not None:
                expected.add(deck)
        r=c['result'];enumeration(r)
        assert r['complete'] and {tuple(x) for x in r['decks']}==expected
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];lengths=[len(full[n]) for n in B.NAMES]
    assert sum(lengths)==1036;source_moves=0;key_replays=0;summaries=[]
    for case in d['controls']:
        src=case['source'];r=case['result'];enumeration(r)
        if src['seed']==647000:
            a,b,labels,deck,inputs,rows=B.regenerate(lengths)
            assert (a,b)==(src['a'],src['b'])
            assert A.digest(dict(a=a,b=b,labels=labels,deck=deck))==src['key_sha256']
        else:
            labels,deck,inputs,rows=A.source(src['seed'],lengths)
            assert A.digest(dict(labels=labels,deck=deck))==src['key_sha256']
        assert labels==src['labels'] and deck==src['deck'] and inputs==src['inputs'] and rows==src['rows']
        assert A.digest(rows)==src['source_sha256'] and A.digest(inputs)==src['input_sha256']
        source_moves+=1036;train_decodes=[];surviving=[]
        assert len(r['decodes'])==len(r['decks'])
        for key,saved in zip(r['decks'],r['decodes']):
            assert sorted(key)==list(range(13)) and saved['deck']==key
            train=decode([rows[p] for p in TRAIN],labels,key)
            reserve=decode([rows[p] for p in RESERVE],labels,key)
            assert train is not None and train==saved['train'] and reserve==saved['reserve']
            assert A.digest(dict(labels=labels,deck=key))==saved['key_sha256']
            train_decodes.append(train)
            if reserve is not None:
                surviving.append(reserve)
            key_replays+=1
        assert r['original_key_present']==(deck in r['decks'])
        if r['complete']:
            assert deck in r['decks']
        assert common(train_decodes)==r['train_consensus']
        expected=common(surviving) if r['complete'] else None
        assert expected==r['reserve_consensus_after_ciphertext_filter']
        assert len(surviving)==r['reserve_valid_keys']
        exact=expected==[inputs[p] for p in RESERVE]
        assert exact==r['reserve_exact_after_filter']
        known=sum(x is not None for row in expected or [] for x in row)
        if expected is not None:
            assert all(x is None or x==truth for p,row in zip(RESERVE,expected) for x,truth in zip(row,inputs[p]))
        summaries.append(dict(seed=src['seed'],complete=r['complete'],train_keys=len(r['decks']),
                              reserve_valid_keys=len(surviving),reserve_consensus_codes=known,
                              reserve_exact=exact,seconds=r['seconds']))
    assert d['actual_fits']==0 and d['all_complete']==all(c['result']['complete'] for c in d['controls'])
    report=dict(status='PASS',tiny_cases=len(d['tiny']),exhaustive_tiny_decks=tiny_decks,
                independently_regenerated_source_moves=source_moves,full_initial_key_replays=key_replays,
                summaries=summaries,large_completeness_independently_proved=False,
                independent_physical_audit_sha256=hashlib.sha256(PHYSICAL.read_bytes()).hexdigest(),
                independent_affine_audit_sha256=hashlib.sha256(AFFINE.read_bytes()).hexdigest(),
                receipt_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
                audit_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (HERE/'audit.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report),flush=True)


if __name__=='__main__':
    main()
