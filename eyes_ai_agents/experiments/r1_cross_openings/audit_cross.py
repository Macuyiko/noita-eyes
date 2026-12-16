from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

from cross import (HERE, PARTITION, digest, native, patched_source, serialize, setup,
                   target_task, tasks, unresolved)

sys.path.insert(0,str(HERE.parent/'r1_boundary_depth'))
from audit_depth import fallback


def independent_endpoints(rows,steps,history,e3_ends):
    first = {row[end]:end%4 for row,end in zip(rows,history)}
    first_ordinary = {c for row,n in zip(rows,history) for c in row[:n]}
    assert len(first)==len(set(first.values())) and not (first.keys() & first_ordinary)
    all_slots = set(range(83))
    retained = []
    for endpoint in range(history[0]+1,len(rows[0])+1):
        for zero_fallback in (False,True):
            if zero_fallback and endpoint != history[0]+1:
                continue
            domains = [all_slots.copy() for _ in range(83)]
            for card,slot in first.items():
                domains[card] &= {slot}
            for card in first_ordinary:
                domains[card] -= {0,1,2,3}
            residues = defaultdict(set)
            for panel, ends in ((4,e3_ends),(0,(endpoint,))):
                row = rows[panel]
                start = history[panel]+1
                shift = steps[history[panel]%2] % 83
                for end in ends:
                    slots = {(shift+i)%83 for i in range(4)}
                    for t in range(start,end):
                        card = row[t]
                        domains[card] -= slots
                        if t-start >= fallback(row,start):
                            residues[shift,card].add(t-start)
                    width = end-start
                    if end < len(row):
                        alias = width%4
                        if panel==0 and zero_fallback:
                            domains[row[end-1]] &= {shift}
                            alias = 1
                        domains[row[end]] &= {(shift+alias)%83}
                    shift = (shift+steps[width%2]) % 83
                    start = end+1
            if any(not any(len({t%k for t in s})==1 for k in (2,3)) for s in residues.values()):
                continue
            owners = {}

            def assign(label, seen):
                for slot in sorted(domains[label]):
                    if slot in seen:
                        continue
                    seen.add(slot)
                    if slot not in owners or assign(owners[slot],seen):
                        owners[slot] = label
                        return True
                return False

            if all(assign(label,set()) for label in sorted(range(83),key=lambda c:len(domains[c]))):
                retained.append(endpoint)
                break
    return retained


def main():
    setup()
    prior = (PARTITION/'third.json').read_bytes()
    current = (HERE/'result.json').read_bytes()
    output = json.loads(current)
    assert output['prior_sha256'] == digest(prior)
    assert output['runner_sha256'] == digest((HERE/'cross.py').read_bytes())
    assert output['source_sha256'] == digest(patched_source())
    needed = [r for r in json.loads(prior)['trials'] if r['status']=='CAP']
    metadata, jobs = tasks(needed)
    assert output['input_sha256'] == digest(serialize(jobs))
    counts = defaultdict(Counter)
    fits = 0
    for row, expected, job in zip(output['trials'],metadata,jobs,strict=True):
        for k,v in expected.items():
            assert row[k] == json.loads(json.dumps(v))
        (core,seed,e3_second,e3_third), fixed = job
        rows,steps,history,quartets,depths = core
        assert row['status'] == row['stages'][-1]['status']
        assert all(s['status']=='FIT' for s in row['stages'][:-1])
        assert len(row['stages'])==2 or row['status']!='FIT'
        for s,depth in zip(row['stages'],depths):
            assert s['depth'] == depth
            if s['status']=='FIT':
                for p,b,e in fixed:
                    positions = s['paths'][p]
                    i = positions.index(b-1)+1
                    assert (positions[i] if i<len(positions) else len(rows[p]))==e
                native.verify_witness(rows,steps,depth,s,quartets)
                fits += 1
        counts[row['label']][row['status']] += 1
    for original in needed:
        rows,steps,h,_,_ = target_task(original,[8])
        independent = independent_endpoints(rows,steps,h,(original['end'],original['third']))
        assert independent == [v['e1_second'] for v in metadata if v['label']==original['label']]
    for control, result in zip(unresolved({})[1], output['calibration'],strict=True):
        assert result[0]['paths'] == control['fixture']['paths']
    report = dict(result_sha256=digest(current),counts=counts,partial_witnesses= fits,
          remaining=[dict(label=r['label'],raw_e1_second=r['e1_second']+int(r['label'][-1]))
                     for r in output['trials'] if r['status']!='NO'],
          excluded=sum(set(v)=={'NO'} for v in counts.values()))
    (HERE/'audit.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    main()
