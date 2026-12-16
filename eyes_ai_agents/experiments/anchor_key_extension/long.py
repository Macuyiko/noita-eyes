import importlib.util
import json
import random
import sys
from pathlib import Path
from time import monotonic

import numpy as np
from numba import set_num_threads


HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('anchor_prefix_extension', HERE/'run.py')
engine = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = engine
spec.loader.exec_module(engine)


def main(depths, output_name):
    set_num_threads(6)
    source_bytes = (HERE/'result.json').read_bytes()
    source = json.loads(source_bytes)
    data = engine.CORPUS.read_bytes()
    assert engine.sha(data)==source['corpus_sha256']
    assert engine.sha((HERE/'run.py').read_bytes())==source['code_sha256']
    ct = json.loads(data)
    rows = [ct['full'][n][1:] for n in ct['names']]
    assert sum(map(len,rows))==1027
    seed = json.loads((engine.BASE/'extension.json').read_bytes())['seed']
    known,_,_ = engine.plant([r[:64] for r in rows],83,37,(0,1),seed)
    known = [list(row) for row in known]
    control_policy = {int(h):a for h,a in source['known_policy'].items()}
    assert len({tuple(r) for r in known}) == len(known)
    rng = random.Random(381193)
    for row in known:
        deck = source['known_root'].copy()
        for card in row:
            h = deck.index(card)
            a = control_policy[h]
            deck[h],deck[a] = deck[a],deck[h]
            deck = deck[-1:]+deck[:-1]
        while len(row)<82:
            h = rng.choice(sorted(control_policy))
            row.append(deck[h])
            a = control_policy[h]
            deck[h],deck[a] = deck[a],deck[h]
            deck = deck[-1:]+deck[:-1]
    assert engine.extend_key(known,source['known_root'],control_policy,control_policy) == [None]*9

    result = dict(solver_sha256=source['code_sha256'],corpus_sha256=engine.sha(data),
                  code_sha256=engine.sha(Path(__file__).read_bytes()),
                  prefix_result_sha256=engine.sha(source_bytes),
                  control_ct_sha256=engine.sha(json.dumps(known).encode()),depths=list(depths),cases=[])
    def save():
        out = HERE/output_name
        tmp = out.with_suffix('.tmp')
        tmp.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
        tmp.replace(out)

    control_depth = 42
    for kind,dataset in [('plant',known),('eyes',rows)]:
        initial = next(c for c in source['cases'] if c['kind']==kind and c['depth']==42)
        assert initial['best']==0
        key = initial['restarts'][initial['selected']]
        root = np.array(key['root'],np.int32)
        policy = np.array(key['policy'],np.int32)
        last = 42
        for depth in depths:
            if kind=='eyes' and depth>control_depth:
                break
            prefix = np.array([r[:depth] for r in dataset],np.int32)
            baseline = engine.replay(prefix,root,policy,last)[0]
            assert engine.losses(prefix,root,policy,last)[0]==baseline
            start = monotonic()
            vals,roots,policies = engine.batch(prefix,root,policy,last,160000,94192+depth*12)
            best = min((int(s[0]),-int(s[1]),j) for j,s in enumerate(vals))[2]
            cost = int(vals[best,0])
            record = dict(kind=kind,depth=depth,previous=last,baseline=baseline,best=cost,selected=best,
                          wall=monotonic()-start,restarts=[])
            for j,(loss,conc,count) in enumerate(vals):
                assert engine.replay(prefix,roots[j],policies[j],last)[0]==loss
                record['restarts'].append(dict(loss=int(loss),concentration=int(conc),proposals=int(count),
                                               root=roots[j].tolist(),policy=policies[j].tolist()))
            result['cases'].append(record)
            if not cost:
                root,policy = roots[best],policies[best]
                _,heads = engine.replay(prefix,root,policy,last)
                record['first_unreadable_raw'] = engine.extend_key(dataset,root,policy,heads)
                last = depth
                if kind=='plant':
                    control_depth = depth
            save()
            print(kind,depth,baseline,cost,sum(vals[:,2]),record['wall'],flush=True)
            if cost:
                break


if __name__=='__main__':
    main(range(43,55), 'fine.json')
