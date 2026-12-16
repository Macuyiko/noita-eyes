import json
from pathlib import Path
from tempfile import TemporaryDirectory

from partition import (CAPACITY, HERE, NODES, SECONDS, WORKERS, Projection, boundary_prefix,
                       choose_panel, digest, native, replace_once, serialize, setup,
                       source_bytes, target_task, unresolved)


def third_choices(rows, steps, history, panel, second):
    solver = Projection(rows, steps)
    domains, fronts = solver.first_state(history)
    start, shift = fronts[panel]
    ends = set()
    for t, narrowed, _ in solver.choices(panel,start,shift,domains,{}):
        if t != second:
            continue
        if t+1 >= len(rows[panel]):
            ends.add(len(rows[panel]))
        else:
            next_shift = (shift+steps[(t-start) % 2]) % 83
            ends.update(q[0] for q in solver.choices(panel,t+1,next_shift,narrowed,{}))
    return sorted(ends)


def source_third():
    source = source_bytes().decode()
    source = replace_once(source, 'int id, panel, endpoint;', 'int id, panel, endpoint, third;')
    source = replace_once(source, 'input >> job.id >> job.panel >> job.endpoint >> job.steps[0]',
                          'input >> job.id >> job.panel >> job.endpoint >> job.third >> job.steps[0]')
    old = '        bool forced = cursor.panel == job.panel && begin == job.history[cursor.panel] + 1;'
    new = ('        int forced_end = -1;\n'
           '        if (cursor.panel == job.panel) {\n'
           '            if (begin == job.history[cursor.panel]+1) forced_end = job.endpoint;\n'
           '            if (begin == job.endpoint+1) forced_end = job.third;\n'
           '        }\n'
           '        bool forced = forced_end >= 0;')
    source = replace_once(source,old,new)
    for before, after in [('t == job.endpoint','t == forced_end'),
                          ('t >= job.endpoint','t >= forced_end'),
                          ('job.endpoint == int(row.size())','forced_end == int(row.size())')]:
        assert before in source
        source = source.replace(before, after)
    return source.encode()


def serialize_third(jobs):
    base = serialize([(core,panel,second) for core,panel,second,_ in jobs]).decode().splitlines()
    offset = 1
    for core, _panel, _second, third in jobs:
        ident, panel, second, rest = base[offset].split(' ',3)
        base[offset] = f'{ident} {panel} {second} {third} {rest}'
        offset += 2+len(core[0])+len(core[3])
    assert offset == len(base)
    return ('\n'.join(base)+'\n').encode()


def run(directory,jobs):
    payload = serialize_third(jobs)
    (directory/'jobs').write_bytes(payload)
    native.in_docker(directory,'/w/search',('jobs','out',NODES,SECONDS),
                     45+2*SECONDS*((len(jobs)+WORKERS-1)//WORKERS))
    out = [[] for _ in jobs]
    for line in (directory/'out').read_text().splitlines():
        i, depth, status, nodes, *deck = map(int,line.split())
        (rows, steps, history, quartets, depths), panel, second, third = jobs[i]
        assert depth == depths[len(out[i])]
        rec = dict(depth=depth,status=native.STATUSES[status],nodes=nodes)
        if rec['status'] == 'FIT':
            paths = [list(boundary_prefix(row,deck,steps,depth)) for row in rows]
            for index, end in ((1,second),(2,third)):
                assert (paths[panel][index] if len(paths[panel])>index else len(rows[panel])) == end
            rec.update(history=history,deck=deck,paths=paths)
            native.verify_witness(rows,steps,depth,rec,quartets)
        else:
            assert not deck
        out[i].append(rec)
    assert all(out)
    return out,digest(payload)


def main():
    from run_projection import control_catalog
    setup()
    incoming = (HERE/'result.json').read_bytes()
    original = json.loads(incoming)
    caps = [r for r in original['trials'] if r['status']=='CAP']
    assert len(caps)==2 and all(r['panel']==4 and r['end']+int(r['label'][-1])==3 for r in caps)
    jobs, records = [], []
    for rec in caps:
        rows, steps, history, quartets, depths = target_task(rec,[8])
        depths.append(max(map(len,rows))+1)
        core = rows,steps,history,quartets,depths
        ends = third_choices(rows,steps,history,rec['panel'],rec['end'])
        for end in ends:
            jobs.append((core,rec['panel'],rec['end'],end))
            records.append({k:rec[k] for k in ('label','steps','history','panel','end')}|{'third':end})
    calibration, known_paths = [], []
    for rec in unresolved({})[1]:
        fixture = rec['fixture']
        rows, steps = fixture['rows'], fixture['steps']
        history = tuple(rec['true_history'])
        panel, options = choose_panel(rows,steps,history)
        reference = fixture['paths'][panel]
        assert len(reference)>=3 and reference[1] in options
        assert reference[2] in third_choices(rows,steps,history,panel,reference[1])
        core = rows,steps,history,control_catalog(rows)[history],[max(map(len,rows))+1]
        calibration.append((core,panel,*reference[1:3]))
        known_paths.append(fixture['paths'])
    source = source_third()
    native.WORKERS = WORKERS
    with TemporaryDirectory(prefix='eyes-third-partition-') as tmp:
        directory = Path(tmp)
        (directory/'search.cpp').write_bytes(source)
        (directory/'slot_inventory.h').write_bytes((CAPACITY/'slot_inventory.h').read_bytes())
        native.in_docker(directory,'g++',('-std=c++17','-O3','-fopenmp','-Wall',
                                         'search.cpp','-o','search'),60)
        controls, control_hash = run(directory,calibration)
        assert [s[0]['paths'] for s in controls] == known_paths
        print('third endpoints verified on both plants; target shards',len(jobs),flush=True)
        result, target_hash = run(directory,jobs)
    output = dict(previous_sha256=digest(incoming),source_sha256=digest(source),
                  runner_sha256=digest(Path(__file__).read_bytes()), controls=controls,
                  control_input_sha256=control_hash, input_sha256=target_hash,
                  trials=[r | dict(status=t[-1]['status'],stages=t)
                          for r,t in zip(records,result,strict=True)])
    (HERE/'third.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')
    for r in output['trials']:
        print(r['label'],r['third'],[(s['depth'],s['status'],s['nodes']) for s in r['stages']],flush=True)


if __name__ == '__main__':
    main()
