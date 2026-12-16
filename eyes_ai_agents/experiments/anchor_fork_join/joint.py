import json
import random
from pathlib import Path

from run import CORPUS, HERE, decode, digest, solve


def plant(record,n_before,n_after,seed):
    rng = random.Random(seed)
    policy = record['policy'].copy()
    extra = sorted(set(range(83))-{1,2}-policy.keys())
    for h in rng.sample(extra,37-len(policy)):
        policy[h] = rng.randrange(2)
    deck = record['root'].copy()
    prefix = []
    for _ in range(n_before):
        head = rng.choice(sorted(policy))
        anchor = policy[head]
        deck = deck[1:] + deck[:1]
        deck[head],deck[anchor] = deck[anchor],deck[head]
        prefix.append(deck[head])
    prefix.reverse()
    assert decode(deck,policy,prefix)==record['root']
    deck = record['joined'].copy()
    postfix = []
    for _ in range(n_after):
        head = rng.choice(sorted(policy))
        card = deck[head]
        postfix.append(card)
        deck = decode(deck,policy,[card])
    return prefix,postfix


def main():
    data = CORPUS.read_bytes()
    source = (HERE/'result.json').read_bytes()
    ct = json.loads(data)['full']
    reviewed = json.loads(source)
    assert reviewed['code_sha256']==digest((HERE/'run.py').read_bytes())
    assert reviewed['corpus_sha256']==digest(data) and sum(map(len,ct.values()))==1036
    rows = {case['case']:case for case in reviewed['cases']}
    result = dict(corpus_sha256=digest(data),code_sha256=digest(Path(__file__).read_bytes()),
                  original_result_sha256=digest(source),cases=[])

    def launch(case,stages,coords,seconds):
        log = HERE/(case+'.log')
        record = solve(stages,83,37,seconds,16,log)
        record.update(case=case,coordinates=coords,stage_sha256=digest(json.dumps(stages).encode()),
                      log_sha256=digest(log.read_bytes()),budget=seconds)
        result['cases'].append(record)
        final = HERE/'joint.json'
        staged = final.with_suffix('.tmp')
        staged.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
        staged.replace(final)
        print(case,record['status'],record['seconds'],flush=True)
        return record

    for i,(group,l,r,begin,bridge,fork,stop) in enumerate([
            ('ew','E1','W1',25,30,33,38),('ee','E4','E5',21,26,28,30)]):
        assert all(rows[f'{part}_{group}_0']['status']=='INFEASIBLE' and
                   rows[f'{part}_{group}_1']['status']=='OPTIMAL' for part in ['first','second'])
        coords = [(l,r,begin,bridge),(l,None,bridge,fork),(l,r,fork,stop)]
        local = [(ct[l][s:e],None if r is None else ct[r][s:e]) for l,r,s,e in coords]
        record = launch('delayed_'+group+'_local',local,coords,20)
        if 'root' not in record:
            continue
        tail = stop
        while ct[l][tail]==ct[r][tail]:
            tail+=1
        assert ct[l][1:begin]==ct[r][1:begin] and tail>stop
        pre,post = plant(record,begin-1,tail-stop,12400+i)
        scope = [(l,None,1,begin)]+coords+[(l,None,stop,tail)]
        control_stages = [(pre,None)] + local + [(post,None)]
        planted = launch('delayed_'+group+'_plant',control_stages,scope,45)
        if 'root' not in planted:
            continue
        target = [(ct[l][s:e],None if r is None else ct[r][s:e]) for l,r,s,e in scope]
        launch('delayed_'+group+'_eyes',target,scope,45)


if __name__=='__main__':
    main()
