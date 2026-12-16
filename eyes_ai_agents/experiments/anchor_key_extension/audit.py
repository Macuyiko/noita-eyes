import json
import random
from collections import Counter, deque
from pathlib import Path

from long import HERE, engine


def step(deck,head,anchor):
    deck[head],deck[anchor] = deck[anchor],deck[head]
    deck.rotate(1)


def read_heads(row,root,policy):
    deck = deque(root)
    for label in row:
        head = deck.index(label)
        yield head
        step(deck,head,policy[head])


def score(rows,root,policy,depth,previous):
    weights = Counter()
    for row in rows:
        for index,h in enumerate(read_heads(row[:depth],root,policy)):
            weights[h] += 3 if index<previous else 1
    blocked = weights.pop(1,0)+weights.pop(2,0)
    ordered = sorted(weights,key=lambda h:(-weights[h],h))
    penalty = int(set(policy[h] for h in ordered)!={0,1})
    loss = blocked+sum(weights[h] for h in ordered[37:])+penalty
    return loss,sum(v*v for v in weights.values()),set(ordered[:37])


def first_failure(rows,root,policy,heads):
    return [next((i for i,h in enumerate(read_heads(row,root,policy),1) if h not in heads),None)
            for row in rows]


def main():
    data = engine.CORPUS.read_bytes()
    ct = json.loads(data)
    rows = [ct['full'][n][1:] for n in ct['names']]
    assert sum(map(len,rows))==1027
    base = (HERE/'result.json').read_bytes()
    source = json.loads(base)
    assert source['code_sha256']==engine.sha((HERE/'run.py').read_bytes())
    assert source['corpus_sha256']==engine.sha(data)
    prior = (engine.BASE/'result.json').read_bytes()
    prior_extension = (engine.BASE/'extension.json').read_bytes()
    assert source['prior_result_sha256']==engine.sha(prior)
    assert source['prior_extension_sha256']==engine.sha(prior_extension)
    seed = json.loads(prior_extension)['seed']
    known,root_hash,policy_hash = engine.plant([r[:64] for r in rows],83,37,(0,1),seed)
    roots = source['known_root']
    policy = {int(h):a for h,a in source['known_policy'].items()}
    assert engine.sha(bytes(roots))==root_hash
    assert engine.sha(json.dumps(policy,sort_keys=True).encode())==policy_hash
    assert first_failure(known,roots,policy,policy)==[None]*9
    extended = []
    rng = random.Random(381193)
    for row in known:
        deck = deque(roots)
        suffix = []
        for c in row:
            head = deck.index(c)
            step(deck,head,policy[head])
        for _ in range(82-64):
            head = rng.choice(sorted(policy))
            suffix.append(deck[head])
            step(deck,head,policy[head])
        extended.append(list(row)+suffix)
    assert first_failure(extended,roots,policy,policy)==[None]*9

    output = dict(corpus_sha256=engine.sha(data),stages={},checked_candidates=0)
    for file,script in [('result.json','run.py'),('long.json','long_coarse.py'),('fine.json','long.py')]:
        receipt_bytes = (HERE/file).read_bytes()
        receipt = json.loads(receipt_bytes)
        assert receipt['corpus_sha256']==engine.sha(data)
        assert receipt['code_sha256']==engine.sha((HERE/script).read_bytes())
        if file=='result.json':
            start_plant = receipt['seed_case']
            start_eyes = next(c for c in json.loads(prior)['cases'] if c['case']=='eyes_1_2_26')
            seeds = {kind:(values['root'],[values['policy'].get(str(h),0) for h in range(83)])
                     for kind,values in [('plant',start_plant),('eyes',start_eyes)]}
            datasets = {'plant':known,'eyes':rows}
        else:
            assert receipt['prefix_result_sha256']==engine.sha(base)
            assert receipt['solver_sha256']==source['code_sha256']
            assert receipt['control_ct_sha256']==engine.sha(json.dumps(extended).encode())
            starts = {s['kind']:s['restarts'][s['selected']] for s in source['cases'] if s['depth']==42}
            seeds = {k:(v['root'],v['policy']) for k,v in starts.items()}
            datasets = {'plant':extended,'eyes':rows}
        summary = []
        for result in receipt['cases']:
            kind,depth,previous = (result[name] for name in ['kind','depth','previous'])
            data_rows = datasets[kind]
            initial = seeds[kind]
            assert score(data_rows,*initial,previous,previous)[0]==0
            assert score(data_rows,*initial,depth,previous)[0]==result['baseline']
            candidates = result['restarts']
            for candidate in candidates:
                root,bits = candidate['root'],candidate['policy']
                assert sorted(root)==list(range(83)) and set(bits)<={0,1}
                value,concentration,_ = score(data_rows,root,bits,depth,previous)
                assert (value,concentration)==(candidate['loss'],candidate['concentration'])
                assert 1<=candidate['proposals']<=160000
            assert len(candidates)==12
            selected = min(range(12),key=lambda j:(candidates[j]['loss'],-candidates[j]['concentration'],j))
            assert selected==result['selected'] and result['best']==candidates[selected]['loss']
            certificate = candidates[selected]
            if not result['best']:
                pair = certificate['root'],certificate['policy']
                _,_,heads = score(data_rows,*pair,depth,previous)
                assert first_failure(data_rows,*pair,heads)==result['first_unreadable_raw']
                assert all(h is None or h>depth for h in result['first_unreadable_raw'])
                seeds[kind] = pair
            output['checked_candidates'] += len(candidates)
            summary.append(dict(kind=kind,depth=depth,best=result['best'],
                                proposals=sum(c['proposals'] for c in candidates),
                                next_unreadable=result.get('first_unreadable_raw')))
        passes = {kind:max([26 if file=='result.json' else 42]+
                           [c['depth'] for c in summary if c['kind']==kind and c['best']==0])
                  for kind in datasets}
        assert all(c['depth']<=passes['plant'] for c in summary if c['kind']=='eyes')
        output['stages'][file] = dict(receipt_sha256=engine.sha(receipt_bytes),runs=summary,passes=passes)
    output.update(status='PASS',code_sha256=engine.sha(Path(__file__).read_bytes()))
    (HERE/'audit.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')
    print('PASS',output['checked_candidates'],{file:s['passes'] for file,s in output['stages'].items()})


if __name__=='__main__':
    main()
