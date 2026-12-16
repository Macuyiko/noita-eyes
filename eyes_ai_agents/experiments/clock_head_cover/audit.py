from hashlib import sha256
import json

from run_cover import HERE, bytes_for, sets_for


def digest(blob):
    return sha256(blob).hexdigest()


def read(name):
    blob = (HERE/f'{name}.json').read_bytes()
    return json.loads(blob),digest(blob)


def replay(rows, record):
    ranks = record['ranks']
    assert sorted(ranks)==list(range(83))
    deck = [ranks.index(i) for i in range(83)]
    used = set()
    for row in rows:
        for t,label in enumerate(row):
            head = (ranks[label]-t)%83
            used.add(head)
            assert deck[(head+t)%83]==label
    assert digest(bytes(ranks))==record['key_sha256']
    assert used==set(record['heads'])
    return len(used)


def main():
    source=(HERE.parent.parent/'data'/'corpus.json').read_bytes()
    corpus=json.loads(source)
    raw=[corpus['full'][n] for n in corpus['names']]
    assert sum(map(len,raw))==1036 and len(raw)==9
    res,h0=read('result')
    middle,h1=read('wider')
    extent,h2=read('stretch')
    final,h3=read('final')
    obtained,h4=read('witness')
    dense,h5=read('dense_audit')
    repeat,h6=read('rename')
    assert all(r['corpus_sha256']==digest(source) for r in (res,extent,final,obtained,repeat))
    assert [x['prior_sha256'] for x in (extent,final,obtained,dense,repeat)]==[h1,h2,h0,h0,h3]
    assert middle['previous_sha256']==h0
    assert res['source_sha256']==digest((HERE/'cover.cpp').read_bytes())==final['cpp_sha256']['cover.cpp']
    assert final['cpp_sha256']['headsets.cpp']==digest((HERE/'headsets.cpp').read_bytes())
    assert obtained['cpp_sha256']==digest((HERE/'witness.cpp').read_bytes())
    for receipt,field,file in [(res,'runner_sha256','run_cover.py'),(middle,'source_sha256','wider.py'),
         (extent,'source_sha256','stretch.py'),(final,'code_sha256','final_scan.py'),
         (obtained,'driver_sha256','get_witness.py'),(dense,'source_sha256','audit_dense.py'),
         (repeat,'code_sha256','rename.py')]:
        assert receipt[field]==digest((HERE/file).read_bytes())
    summary={}
    for offset in (0,1):
        rows=[r[offset:] for r in raw]
        shapes=sets_for(rows,83)
        case = [r for src in (res,middle,extent,final) for r in src['trials']
                if r['offset']==offset and r.get('kind','cover')=='cover']
        assert [r['cap'] for r in case]==list(range(40,55))
        for r in case:
            assert r['input_sha256']==digest(bytes_for([(shapes,r['cap'])]))
            if r['status']=='FIT':
                assert replay(rows,r)<=r['cap']
        check,=[r for r in final['trials'] if r['offset']==offset and r['kind']=='headsets']
        assert check['cap']==50
        assert check['input_sha256']==digest(bytes_for([(shapes,50)]))
        witness=obtained['witnesses'][offset]
        lower=max(r['cap'] for r in case if r['status']=='NO')+1
        upper=replay(rows,witness)
        assert lower<=upper
        summary[offset] = dict(lower=lower,upper=upper,
            unresolved_exact=[r['cap'] for r in case if r['status']=='CAP'],
            independent_50=check['status'],dense_minimum=dense['results'][offset]['dense_minimum'],
            dense_42=dense['results'][offset]['dense_assignments_by_width'],
            minimum_doubling_pairs=max(0,2*lower-83),
            witness_doubling_pairs=sum((r-1)%83 in set(witness['heads']) for r in witness['heads']))
    for fixture in res['calibration']:
        deck=fixture['key']
        assert digest(bytes(deck))==fixture['key_sha256']
        assert [[deck[(t+h)%83] for t,h in enumerate(word)] for word in fixture['words']]==fixture['rows']
        assert replay(fixture['rows'],fixture['result'])<=fixture['width']
    assert replay(res['calibration'][0]['rows'],final['control'])<=26
    perm=repeat['map']
    reflected=[[] for _ in perm]
    for c,positions in enumerate(sets_for([row[1:] for row in raw],83)):
        reflected[perm[c]]=sorted({(-t)%83 for t in positions})
    assert repeat['input_sha256']==digest(bytes_for([(reflected,52)]))
    report=dict(receipts=[h0,h1,h2,h3,h4,h5,h6],head_bounds=summary,
                reflection_52=repeat['result']['status'],full_target_replays=[1036,1027])
    (HERE/'audit.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    main()
