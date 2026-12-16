from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import time
import fitter
import rotation_helper as rotations
import source
import oracle

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def integer(maps):
    return [{int(k):v for k,v in m.items()} for m in maps]


def pattern_for(candidate,diagnostic):
    indices = sorted(j for j,n in Counter(diagnostic['odd_xor_cycle']).items() if n%2)
    degree = Counter(); parity = 0
    for j in indices:
        e = diagnostic['constraints'][j]
        degree[e['source']] += 1; degree[e['target']] += 1
        parity ^= e['parity']
    assert parity == 1 and all(n%2 == 0 for n in degree.values())
    blocks = sorted(degree)
    pattern = sorted([sorted(candidate['blocks'][b]) for b in blocks])
    assert all(len(b) == 3 for b in pattern)
    return pattern,indices


def phase(maps,panels,n,name,budget,workers,windows=()):
    start = time.monotonic()
    cuts,trace = [],[]
    rank_cuts = []
    anchor = None
    if windows:
        forced = {x for m in maps for a,b in m.items() if a != b for x in (a,b)}
        anchor = max(p for p in range(1,40) if panels['E2'][p] in forced)
    status = 'UNKNOWN_CALL_CAP'
    for iteration in range(64):
        remaining = budget-(time.monotonic()-start)
        if remaining <= .01:
            status = 'UNKNOWN_BUDGET'; break
        f = fitter.fit(maps,[3]*n+[2],n,f'{name}_{iteration:03}',remaining,workers,panels,cuts,windows,rank_cuts)
        record = {'fit':f,'prior_cuts':len(cuts),'prior_rank_cuts':len(rank_cuts)}
        trace.append(record)
        if f['status'] not in ('OPTIMAL','FEASIBLE'):
            status = 'NATIVE_INFEASIBLE' if f['status'] == 'INFEASIBLE' else 'UNKNOWN_NATIVE'
            break
        present = {tuple(b) for b in f['blocks'][:-1]}
        assert all(not all(tuple(b) in present for b in pattern) for pattern in cuts)
        classes = oracle.classes_for(f['blocks'])
        assert all(not oracle.satisfies(r['cube'],classes,n) for r in rank_cuts)
        diagnostic = rotations.analyze(f['blocks'],maps,f['block_actions'])
        record['rotation'] = diagnostic
        if diagnostic['status'] == 'ROTATION_COMPATIBLE':
            if windows:
                rank = oracle.conflicts(panels['E2'],f['blocks'],anchor,[(40+k,75+k) for k in range(31)])
                record['rank'] = rank
                if rank['status'] == 'RANK_CONFLICT':
                    if len(rank_cuts)+len(rank['selected']) > 2048:
                        status = 'UNKNOWN_CUBE_CAP'; break
                    rank_cuts.extend(rank['selected'])
                    record['added_rank_cuts'] = len(rank['selected'])
                    print(name,'rank conflicts',len(rank['conflicts']),'new cubes',len(rank['selected']),'total',len(rank_cuts),flush=True)
                    continue
            status = 'COMPATIBLE'; break
        pattern,indices = pattern_for(f,diagnostic)
        assert pattern not in cuts
        cuts.append(pattern)
        record['cut'] = {'pattern':pattern,'equation_indices':indices}
        print(name,'cut',len(cuts),'triples',len(pattern),flush=True)
    result = {'status':status,'seconds':time.monotonic()-start,'budget':budget,'workers':workers,
              'seed':708,'calls':len(trace),'cuts':cuts,'rank_cuts':rank_cuts,'trace':trace,'anchor':anchor}
    (HERE/f'{name}.json').write_text(json.dumps(result,indent=2)+'\n')
    print(name,status,'calls',len(trace),'cuts',len(cuts),result['seconds'],flush=True)
    return result


def tiny_oracle(case):
    maps,panels = case['maps'],case['panels']
    count = 0
    for aux in itertools.combinations(range(8),2):
        rest = sorted(set(range(8))-set(aux))
        for pair in itertools.combinations(rest[1:],2):
            a = {rest[0],*pair}; blocks = [sorted(a),sorted(set(rest)-a),list(aux)]
            if not source.legal(panels,blocks):
                continue
            q = []; valid = True
            for m in maps:
                if any(m[x] != x for x in aux):
                    valid = False; break
                images = [{m[x] for x in block} for block in blocks[:2]]
                if not all(image in (set(blocks[0]),set(blocks[1])) for image in images):
                    valid = False; break
                q.append([0 if image == set(blocks[0]) else 1 for image in images]+[2])
            if valid:
                count += any(rotations.rotation_exists(blocks,maps,q,signs) for signs in itertools.product((0,1),repeat=2))
    return count


def guard_oracle():
    count = 0
    prefixes = list(itertools.product(range(4),repeat=3))
    for first,second in itertools.product(prefixes,repeat=2):
        panels = {'A':[7,*first], 'B':[7,*second]}
        guards = fitter.entry_guards(panels,[('A',4,4,'B',4)])
        for aux in itertools.combinations(range(8),2):
            aset = set(aux)
            a = [p for p in range(1,4) if panels['A'][p] not in aset]
            b = [p for p in range(1,4) if panels['B'][p] not in aset]
            selected = [(p,q) for j,p,q,x,y,gap in guards
                        if x not in aset and y not in aset and set(gap) <= aset]
            assert selected == ([(a[-1],b[-1])] if a and b else [])
            count += 1
    print('entry guard oracle',count,flush=True)
    return count


def main():
    start = time.monotonic()
    corpus = json.loads((ROOT/'data/corpus.json').read_text())['full']
    assert sum(map(len,corpus.values())) == 1036
    guard_cases = guard_oracle()
    rank_tiny = oracle.tiny()
    (HERE/'rank_tiny.json').write_text(json.dumps(rank_tiny,indent=2)+'\n')
    print('rank cube tiny',rank_tiny['cube_count'],rank_tiny['alternative_validations'],flush=True)
    sources = [source.plant(seed,{name:len(row) for name,row in corpus.items()}) for seed in (708000,708001)]
    old = json.loads((ROOT/'experiments/joint_face_pivot/tiny_sources.json').read_text())
    small = [{'maps':integer(c['maps']),'panels':c['panels']} for c in old]
    for c in small[:4]:
        maps = [m.copy() for m in c['maps']]
        triple = sorted(x for x,y in maps[0].items() if x != y)
        flip = {x:x for x in range(8)}
        flip[triple[0]],flip[triple[1]] = triple[1],triple[0]
        small.append({'maps':maps+[flip],'panels':c['panels']})
    for c in small:
        c['oracle_partitions'] = tiny_oracle(c)
    (HERE/'sources.json').write_text(json.dumps(sources,indent=2)+'\n')
    (HERE/'tiny_sources.json').write_text(json.dumps(small,indent=2)+'\n')
    for j,c in enumerate(small):
        f = phase(c['maps'],c['panels'],2,f'tiny_{j}',10,1)
        assert (f['status'] == 'COMPATIBLE') == (c['oracle_partitions'] > 0)
        assert f['status'] in ('COMPATIBLE','NATIVE_INFEASIBLE')
        c['phase'] = f
    controls = []; gate = True
    for j,s in enumerate(sources):
        f = phase(s['maps'],s['panels'],27,f'source_{j}',180,16,source.WINDOWS)
        controls.append(f)
        gate &= f['status'] == 'COMPATIBLE'
        if not gate:
            break
    maps = source.maps_for(corpus)
    target = phase(maps,corpus,27,'actual',180,16,source.WINDOWS) if gate else None
    paths = [ROOT/'data/corpus.json',ROOT/'experiments/joint_face_pivot/tiny_sources.json',HERE/'PLAN.md',
             HERE/'run.py',HERE/'fitter.py',HERE/'source.py',HERE/'codec.py',HERE/'rotation_helper.py',
             HERE/'sources.json',HERE/'tiny_sources.json',HERE/'oracle.py',HERE/'rank_tiny.json']
    result = {'rank_tiny_counts':{k:v for k,v in rank_tiny.items() if k != 'fixtures'},'guard_oracle_cases':guard_cases,'tiny':small,'controls':controls,'target_admitted':gate,'actual_maps':maps,'actual':target,
              'seconds':time.monotonic()-start,'hashes':{str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in paths}}
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__ == '__main__':
    main()
