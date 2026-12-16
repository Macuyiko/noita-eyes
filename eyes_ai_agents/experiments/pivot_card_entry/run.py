import hashlib
import itertools
import json
from pathlib import Path
import time
import codec
import rotation_helper

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WINDOWS = [('E2',40,71,'E2',75),('E4',58,90,'E5',59),
           ('E4',69,102,'W4',72),('E1',34,50,'W1',34)]


def extend(known,n,a,b):
    if a in known and known[a] != b:
        return None,'SOURCE_CONFLICT'
    inverse = {y:x for x,y in known.items()}
    if b in inverse and inverse[b] != a:
        return None,'TARGET_CONFLICT'
    out = dict(known); out[a] = b
    free_a = [x for x in range(n) if x not in out]
    free_b = [x for x in range(n) if x not in out.values()]
    out.update(zip(free_a,free_b))
    return [out[x] for x in range(n)],None


def check_chart(panels,blocks,stored):
    n = len(blocks)-1
    classes = {x:b for b,block in enumerate(blocks) for x in block}
    entries,quotients,maps = [],[],[]
    for j,(name,start,end,other,offset) in enumerate(WINDOWS):
        pairs = list(zip(panels[name][start:end],panels[other][offset:offset+end-start]))
        m = dict(pairs); maps.append(m)
        required = {}; evidence = {}
        for x,y in m.items():
            if classes[x] == n:
                assert x == y
                continue
            a,b = classes[x],classes[y]
            assert a not in required or required[a] == b
            required[a] = b; evidence[a] = [x,y]
        assert len(set(required.values())) == len(required)
        p = max(i for i in range(1,start) if classes[panels[name][i]] != n)
        q = max(i for i in range(1,offset) if classes[panels[other][i]] != n)
        x,y = panels[name][p],panels[other][q]
        a,b = classes[x],classes[y]
        completed,conflict = extend(required,n,a,b)
        record = {'map':j,'first':[name,p,x],'second':[other,q,y],'entry_cards':[a,b],
                  'first_aux_gap':panels[name][p+1:start],'second_aux_gap':panels[other][q+1:offset],
                  'stored_completion_passes':stored[j][a] == b,'status':conflict or 'EXTENDS'}
        if conflict:
            source = a if conflict == 'SOURCE_CONFLICT' else next(u for u,v in required.items() if v == b)
            record.update(conflicting_card_edge=[source,required[source]],raw_edge=evidence[source])
        entries.append(record)
        quotients.append(completed+[n] if completed else None)
    good = all(q is not None for q in quotients)
    cyclic = rotation_helper.analyze(blocks,maps,quotients) if good else None
    assert not cyclic or cyclic['status'] == 'ROTATION_COMPATIBLE'
    return {'status':'ENTRY_COMPATIBLE' if good else 'FROZEN_PARTITION_REJECTED',
            'entries':entries,'quotient_completions':quotients,'cyclic_completion':cyclic}


def preflight():
    oracle_cases = 0
    for n in (2,3,4):
        permutations = list(itertools.permutations(range(n)))
        for p in permutations:
            for mask in range(1<<n):
                known = {x:p[x] for x in range(n) if mask>>x&1}
                for a,b in itertools.product(range(n),repeat=2):
                    completed,_ = extend(known,n,a,b)
                    expected = any(q[a] == b and all(q[x] == y for x,y in known.items()) for q in permutations)
                    assert expected == (completed is not None)
                    oracle_cases += 1
    states = [list(zip(p,o)) for p in itertools.permutations(range(2)) for o in itertools.product(range(3),repeat=2)]
    cases = face_failures = 0; digest = hashlib.sha256()
    for first in states:
        for second in states:
            for a,b in itertools.product(range(3),repeat=2):
                outa,statea = codec.encrypt([a],first)
                outb,stateb = codec.encrypt([b],second)
                rename = list(range(8)); cardmap = [None]*2
                for (ca,oa),(cb,ob) in zip(statea,stateb):
                    cardmap[ca] = cb
                    for f in range(3):
                        rename[3*ca+f] = 3*cb+(f-oa+ob)%3
                for word in itertools.product(range(5),repeat=2):
                    wa,_ = codec.encrypt(word,statea); wb,_ = codec.encrypt(word,stateb)
                    assert [rename[x] for x in wa] == wb
                    assert cardmap[outa[0]//3] == outb[0]//3
                    face_failures += rename[outa[0]] != outb[0]
                    record = [v for s in (first,second) for pair in s for v in pair]+[a,b]+list(word)+outa+outb+wa+wb
                    digest.update(bytes(record)); cases += 1
    return {'partial_extension_oracles':oracle_cases,'physical_word_cases':cases,
            'raw_face_entry_failures':face_failures,'physical_receipt_sha256':digest.hexdigest()}


def main():
    start = time.monotonic()
    tests = preflight()
    old = json.loads((ROOT/'experiments/cyclic_pivot_cuts/result.json').read_text())
    sources = json.loads((ROOT/'experiments/cyclic_pivot_cuts/sources.json').read_text())
    controls = []
    for s,phase in zip(sources,old['controls'],strict=True):
        classes = {x:b for b,block in enumerate(s['blocks']) for x in block}
        truth_q = [[classes[p[block[0]]] for block in s['blocks']] for p in s['relative_actions']]
        truth = check_chart(s['panels'],s['blocks'],truth_q)
        assert truth['status'] == 'ENTRY_COMPATIBLE'
        fitted = phase['trace'][-1]['fit']
        check = check_chart(s['panels'],fitted['blocks'],fitted['block_actions'])
        controls.append({'truth':truth,'fitted':check})
    rows = json.loads((ROOT/'data/corpus.json').read_text())['full']
    assert sum(map(len,rows.values())) == 1036
    frozen = old['actual']['trace'][-1]['fit']
    actual = check_chart(rows,frozen['blocks'],frozen['block_actions'])
    paths = [ROOT/'data/corpus.json',ROOT/'experiments/cyclic_pivot_cuts/result.json',
             ROOT/'experiments/cyclic_pivot_cuts/sources.json',HERE/'PLAN.md',HERE/'run.py',HERE/'codec.py',HERE/'rotation_helper.py']
    result = {'preflight':tests,'controls':controls,'actual':actual,'frozen_key_sha256':frozen['witness_sha256'],
              'seconds':time.monotonic()-start,
              'hashes':{str(p.relative_to(ROOT)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}}
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'preflight':tests,'status':actual['status'],'entries':actual['entries'],
                      'fitted_control_statuses':[c['fitted']['status'] for c in controls],'seconds':result['seconds']}))


if __name__ == '__main__':
    main()
