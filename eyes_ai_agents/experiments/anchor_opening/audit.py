import hashlib
import json
import re
from pathlib import Path

from run import CORPUS, HERE, plant


def sha(data):
    return hashlib.sha256(data).hexdigest()


def forward(row, root, policy):
    # Map labels to positions and apply the physical slot permutation directly.
    location = {card:slot for slot,card in enumerate(root)}
    for t,card in enumerate(row):
        head = location[card]
        if head not in policy:
            return t
        anchor = policy[head]
        def destination(slot):
            if slot == head:
                slot = anchor
            elif slot == anchor:
                slot = head
            return (slot+1)%83
        location = {c:destination(s) for c,s in location.items()}
    return len(row)


def main():
    data = CORPUS.read_bytes()
    ct = json.loads(data)
    receipt_file = HERE/'result.json'
    raw_receipt = receipt_file.read_bytes()
    receipt = json.loads(raw_receipt)
    assert receipt['corpus_sha256'] == sha(data)
    assert receipt['code_sha256'] == sha((HERE/'run.py').read_bytes())
    assert sum(len(ct['full'][name]) for name in ct['names'])==1036
    records = {}
    names = set()
    for item in receipt['cases']:
        name = item['case']
        assert name not in names
        names.add(name)
        raw,depth,anchors = item['raw'],item['depth'],tuple(item['anchors'])
        rows = [ct['full'][name][raw:] for name in ct['names']]
        prefixes = [row[:depth] for row in rows]
        if name.startswith('plant_'):
            planted,root_hash,policy_hash = plant([row[:26] for row in rows],83,37,anchors,
                                                 48219+10*raw+len(anchors))
            assert item['plant_root_sha256']==root_hash and item['plant_policy_sha256']==policy_hash
            prefixes = [row[:depth] for row in planted]
            for t in range(depth+1):
                original = [[a[:t]==b[:t] for a in rows] for b in rows]
                control = [[a[:t]==b[:t] for a in prefixes] for b in prefixes]
                assert original==control
        assert item['prefix_sha256']==sha(json.dumps(prefixes).encode())
        log = (HERE/(name+'.log')).read_text(encoding='utf-8')
        started = re.search(r'Starting search at ([\d.]+)s with 16 workers',log)
        assert re.search(r'^status: '+item['status']+r'\s*$',log,re.M)
        record = dict(status=item['status'],started_search_seconds=float(started.group(1)) if started else None,
                      log_sha256=sha((HERE/(name+'.log')).read_bytes()))
        if 'root' in item:
            root = item['root']
            policy = {int(h):a for h,a in item['policy'].items()}
            assert sorted(root)==list(range(83))
            assert len(policy)<=37 and set(policy).issubset(range(83))
            assert set(policy.values()).issubset(anchors)
            assert all((a+1)%83 not in policy for a in policy.values())
            assert all(forward(row,root,policy)==depth for row in prefixes)
            record['active_heads'] = len(policy)
            record['policy_anchor_set'] = sorted(set(policy.values()))
            if name.startswith('eyes_'):
                record['first_unreadable_raw'] = [None if (t:=forward(row,root,policy))==len(row)
                                                 else raw+t for row in rows]
        records[name] = record
    for raw in (0,1):
        for size in (2,3):
            for depth in (3,12,26):
                prefix = f'{raw}_{size}_{depth}'
                control = records['plant_'+prefix]
                if control['status'] not in ('OPTIMAL','FEASIBLE'):
                    assert 'eyes_'+prefix not in records
                    break
                if records['eyes_'+prefix]['status'] not in ('OPTIMAL','FEASIBLE'):
                    break
    out = dict(status='PASS',result_sha256=sha(raw_receipt),audit_code_sha256=sha(Path(__file__).read_bytes()),
               cases=records)
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
    for name,item in records.items():
        print(name,item['status'],item['started_search_seconds'],item.get('first_unreadable_raw'))


if __name__ == '__main__':
    main()
