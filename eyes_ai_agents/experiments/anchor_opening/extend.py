import hashlib
import json
from pathlib import Path

from audit import forward
from run import CORPUS, HERE, digest, plant, solve


def main():
    data = CORPUS.read_bytes()
    ct = json.loads(data)
    original = (HERE/'result.json').read_bytes()
    earlier = json.loads(original)
    assert earlier['code_sha256']==digest((HERE/'run.py').read_bytes())
    assert any(c['case']=='eyes_1_2_26' and c['status']=='OPTIMAL' for c in earlier['cases'])
    assert sum(len(panel) for panel in ct['full'].values())==1036
    rows = [ct['full'][name][1:] for name in ct['names']]
    anchors = (0,1)
    seed = 612908
    synthetic,root_hash,policy_hash = plant([row[:64] for row in rows],83,37,anchors,seed)
    receipt = dict(corpus_sha256=digest(data),previous_result_sha256=digest(original),
                   code_sha256=digest(Path(__file__).read_bytes()),solver_sha256=earlier['code_sha256'],
                   replay_sha256=digest((HERE/'audit.py').read_bytes()),
                   coordinate_offset=1,anchor_set=anchors,seed=seed,
                   plant_root_sha256=root_hash,plant_policy_sha256=policy_hash,cases=[])
    for depth,seconds in ((42,45),(64,75)):
        for kind,suite in [('plant',synthetic),('eyes',rows)]:
            name = f'long_{kind}_1_2_{depth}'
            prefixes = [row[:depth] for row in suite]
            result = solve(prefixes,83,37,anchors,seconds,16,HERE/(name+'.log'))
            result.update(case=name,depth=depth,budget=seconds,
                          prefix_sha256=hashlib.sha256(json.dumps(prefixes).encode()).hexdigest(),
                          log_sha256=digest((HERE/(name+'.log')).read_bytes()))
            if 'root' in result:
                root,policy = result['root'],result['policy']
                assert len(policy)<=37 and all((a+1)%83 not in policy for a in policy.values())
                assert all(forward(row,root,policy)==depth for row in prefixes)
                if kind=='eyes':
                    result['first_unreadable_raw'] = [None if (t:=forward(row,root,policy))==len(row)
                                                     else t+1 for row in rows]
            receipt['cases'].append(result)
            output = HERE/'extension.json'
            staging = output.with_suffix('.tmp')
            staging.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
            staging.replace(output)
            print(name,result['status'],result['seconds'],result['branches'],flush=True)
            if result['status'] not in ('OPTIMAL','FEASIBLE'):
                return


if __name__=='__main__':
    main()
