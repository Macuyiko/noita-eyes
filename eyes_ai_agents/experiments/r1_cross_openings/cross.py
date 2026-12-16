import json
from pathlib import Path
from tempfile import TemporaryDirectory
import sys

HERE = Path(__file__).resolve().parent
PARTITION = HERE.parent/'r1_second_partition'
sys.path.insert(0, str(PARTITION))
from partition import (CAPACITY, Projection, boundary_prefix, digest, native, replace_once,
                       setup, target_task, unresolved)
from third import source_third, serialize_third

NODES, SECONDS, WORKERS = 60_000_000, 105, 11


def patched_source():
    source = source_third().decode()
    source = replace_once(source, '    std::vector<Quartet> quartets;',
        '    std::vector<Quartet> quartets;\n'
        '    std::vector<std::vector<int>> forced_words;')
    source = replace_once(source, '        bool forced = forced_end >= 0;',
        '        int extra = job.forced_words[cursor.panel][begin];\n'
        '        if (extra >= 0) forced_end = extra;\n'
        '        bool forced = forced_end >= 0;')
    source = replace_once(source, '            for (auto& card : q) input >> card;',
        '            for (auto& card : q) input >> card;\n'
        '        for (auto& row : job.rows) job.forced_words.emplace_back(row.size(), -1);\n'
        '        int constraints;\n'
        '        input >> constraints;\n'
        '        while (constraints-- > 0) {\n'
        '            int panel, begin, end;\n'
        '            input >> panel >> begin >> end;\n'
        '            job.forced_words.at(panel).at(begin) = end;\n'
        '        }')
    return source.encode()


def admitted(rows, steps, history, seed_panel, ends, target_panel):
    solver = Projection(rows,steps)
    domains, fronts = solver.first_state(history)
    active = [(*fronts[seed_panel], domains, {})]
    for required in ends:
        next_states = []
        for start, shift, d, known in active:
            for end, options, phases in solver.choices(seed_panel,start,shift,d,known.get(shift,{})):
                if end == required:
                    next_shift = (shift+steps[(end-start)%2]) % 83
                    next_states.append((end+1,next_shift,options,known|{shift:phases}))
        active = next_states
    start, shift = fronts[target_panel]
    return sorted({end for _,_,d,k in active
                   for end,*_ in solver.choices(target_panel,start,shift,d,k.get(shift,{}))})


def verify_opening(rows, history, seed, ends, other_end):
    assert seed == 4
    begin = history[seed]+1
    for p in range(3,9):
        assert history[p] == history[seed]
        assert rows[p][history[p]:ends[-1]+1] == rows[seed][history[seed]:ends[-1]+1]
    for p in range(3):
        assert history[p] == history[0]
        assert rows[p][history[p]:other_end+1] == rows[0][history[0]:other_end+1]
    fixed = []
    for panel in range(3,9):
        fixed.extend([(panel,begin,ends[0]),(panel,ends[0]+1,ends[1])])
    fixed.extend((p,history[p]+1,other_end) for p in range(3))
    return fixed


def serialize(jobs):
    base = serialize_third([item[0] for item in jobs]).decode().splitlines()
    output = [base[0]]
    offset = 1
    for (core,*_), fixed in jobs:
        n = 2+len(core[0])+len(core[3])
        output.extend(base[offset:offset+n])
        output.append(str(len(fixed)))
        output.extend(' '.join(map(str,q)) for q in fixed)
        offset += n
    assert offset == len(base)
    return ('\n'.join(output)+'\n').encode()


def run(directory,jobs):
    data = serialize(jobs)
    (directory/'jobs').write_bytes(data)
    native.in_docker(directory,'/w/search',('jobs','out',NODES,SECONDS),
                     45+2*SECONDS*((len(jobs)+WORKERS-1)//WORKERS))
    received = [[] for _ in jobs]
    for line in (directory/'out').read_text().splitlines():
        i, depth, status, nodes, *deck = map(int,line.split())
        (core, seed, second, third), fixed = jobs[i]
        rows, steps, history, quartets, depths = core
        assert depth == depths[len(received[i])]
        item = dict(depth=depth,status=native.STATUSES[status],nodes=nodes)
        if item['status']=='FIT':
            paths = [list(boundary_prefix(r,deck,steps,depth)) for r in rows]
            assert paths[seed][1:3] == [second,third]
            for panel, begin, end in fixed:
                curve = paths[panel]
                at = curve.index(begin-1)+1
                assert (curve[at] if len(curve)>at else len(rows[panel])) == end
            item.update(history=history,deck=deck,paths=paths)
            native.verify_witness(rows,steps,depth,item,quartets)
        else:
            assert not deck
        received[i].append(item)
    assert all(received)
    return received,digest(data)


def tasks(caps):
    records = []
    jobs = []
    for rec in caps:
        rows, steps, history, quartets, depth = target_task(rec,[8])
        depth.append(max(map(len,rows))+1)
        core = rows,steps,history,quartets,depth
        seed, second, third = rec['panel'], rec['end'], rec['third']
        for end in admitted(rows,steps,history,seed,(second,third),0):
            fixed = verify_opening(rows,history,seed,(second,third),end)
            jobs.append(((core,seed,second,third),fixed))
            records.append(dict(label=rec['label'], steps=steps, history=history, e1_second=end,
                                e3_second=second,e3_third=third,fixed=fixed))
    return records,jobs


def main():
    from run_projection import control_catalog
    setup()
    old = (PARTITION/'third.json').read_bytes()
    caps = [r for r in json.loads(old)['trials'] if r['status']=='CAP']
    assert len(caps)==2
    records,jobs = tasks(caps)
    assert len(jobs)==11
    fixtures, reference = [], []
    for control in unresolved({})[1]:
        f = control['fixture']
        rows,steps,history = f['rows'],f['steps'],tuple(control['true_history'])
        truth = f['paths']
        assert truth[0][1] in admitted(rows,steps,history,4,truth[4][1:3],0)
        core = rows,steps,history,control_catalog(rows)[history],[max(map(len,rows))+1]
        forced = [(0,history[0]+1,truth[0][1]),(1,history[1]+1,truth[1][1])]
        fixtures.append(((core,4,*truth[4][1:3]),forced))
        reference.append(truth)
    source = patched_source()
    native.WORKERS = WORKERS
    with TemporaryDirectory(prefix='eyes-cross-opening-') as tmp:
        d = Path(tmp)
        (d/'search.cpp').write_bytes(source)
        (d/'slot_inventory.h').write_bytes((CAPACITY/'slot_inventory.h').read_bytes())
        native.in_docker(d,'g++',('-std=c++17','-O3','-fopenmp','-Wall','search.cpp','-o','search'),60)
        calibration,calibration_hash = run(d,fixtures)
        assert [r[0]['paths'] for r in calibration] == reference
        print('full control schedules recovered; E1 endpoint shards',len(jobs),flush=True)
        result, hash_ = run(d,jobs)
    output = dict(prior_sha256=digest(old),source_sha256=digest(source),
                  runner_sha256=digest(Path(__file__).read_bytes()),input_sha256=hash_,
                  calibration_sha256=calibration_hash,calibration=calibration,
                  config=dict(nodes=NODES, seconds=SECONDS, workers=WORKERS),
                  trials=[row|dict(status=r[-1]['status'],stages=r)
                          for row,r in zip(records,result,strict=True)])
    (HERE/'result.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')
    for r in output['trials']:
        print(r['label'], r['e1_second'], [(s['depth'],s['status'],s['nodes'])
                                          for s in r['stages']],flush=True)


if __name__ == '__main__':
    main()
