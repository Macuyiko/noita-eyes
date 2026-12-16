import json
from pathlib import Path
from tempfile import TemporaryDirectory

from run_capacity import (HERE, PREVIOUS, TABLES, digest, generated_source, native,
                          setup, target_task, unresolved, NODES, SECONDS)
from run import SHIFTS, plant


def checked_fallbacks():
    count = 0
    for a in SHIFTS:
        for b in SHIFTS:
            fixture = plant([90, 105, 137], (a, b), 1223080+a*5+b)
            for row, plain in zip(fixture['rows'], fixture['plaintext']):
                deck = fixture['root']
                tight = False
                phase = 0
                prev = -1
                for cipher, rank in zip(row, plain):
                    if rank == -1:
                        shift = (a, b)[phase % 2] % 83
                        deck = deck[shift:] + deck[:shift]
                        tight = cipher in deck[:4]
                        phase = 0
                    else:
                        if rank < 29:
                            size, start = 2, 4+2*rank
                        else:
                            size, start = 3, 62+3*(rank-29)
                        if tight:
                            assert cipher == deck[start+phase % size]
                            assert cipher != prev
                            count += 1
                        phase += 1
                    prev = cipher
    assert count
    return count


def main():
    from run_projection import control_catalog
    setup()
    blob = (HERE/'result.json').read_bytes()
    receipt = json.loads(blob)
    base = (PREVIOUS/'search.cpp').read_bytes()
    assert receipt['baseline_sha256'] == digest(base)
    source = generated_source(base).decode()
    assert receipt['generated_sha256'] == digest(source.encode())
    condition = '            if (phase >= skip[cursor.panel][begin] && !add_phase(seen, label, phase)) return moves;'
    assert source.count(condition) == 1
    source = source.replace('        auto seen = phases[shift];',
        '        auto seen = phases[shift];\n'
        '        int skipped = (domains[row[begin-1]] & ordinary_slots) ? skip[cursor.panel][begin] : 0;')
    source = source.replace(condition, '            if (phase >= skipped && !add_phase(seen, label, phase)) return moves;')
    physical_cells = checked_fallbacks()
    eligible = [r for r in receipt['trials'] if r['status'] == 'CAP']
    assert len(eligible) == 4
    jobs = [target_task(r, [8, max(map(len, TABLES[r['label']][0]))+1]) for r in eligible]

    checks, wanted = [], []
    for record in unresolved({})[1]:
        fixture = record['fixture']
        rows = fixture['rows']
        history = tuple(record['true_history'])
        checks.append((rows, fixture['steps'], history, control_catalog(rows)[history],
                       [max(map(len, rows))+1]))
        wanted.append(fixture['paths'])

    native.NODES, native.SECONDS, native.WORKERS = NODES, SECONDS, 4
    with TemporaryDirectory(prefix='eyes-tight-word-start-') as temp:
        directory = Path(temp)
        (directory/'search.cpp').write_bytes(source.encode())
        (directory/'slot_inventory.h').write_bytes((HERE/'slot_inventory.h').read_bytes())
        native.in_docker(directory, 'g++', ('-std=c++17','-O3','-fopenmp','-Wall',
                                           'search.cpp','-o','search'), 60)
        observations, control_hash = native.run_native(directory, checks)
        assert [p[0]['paths'] for p in observations] == wanted
        print('planted schedules recovered; physical ordinary checks', physical_cells, flush=True)
        results, inputs = native.run_native(directory, jobs)

    output = dict(capacity_sha256=digest(blob), runner_sha256=digest(Path(__file__).read_bytes()),
                  generated_sha256=digest(source.encode()), target_input_sha256=inputs,
                  control_input_sha256=control_hash, controls=observations,
                  physical_ordinary_checks=physical_cells,
                  config=dict(nodes=NODES, seconds=SECONDS, workers=native.WORKERS),
                  trials=[dict(label=r['label'], steps=r['steps'], history=r['history'],
                               stages=s, status=s[-1]['status'])
                          for r,s in zip(eligible, results, strict=True)])
    (HERE/'tight.json').write_text(json.dumps(output, indent=2)+'\n', encoding='utf-8')
    for r in output['trials']:
        print(r['label'], r['steps'], r['history'],
              [(s['depth'],s['status'],s['nodes']) for s in r['stages']], flush=True)


if __name__ == '__main__':
    main()
