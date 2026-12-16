import json
import random
import subprocess
import tempfile
from pathlib import Path

from run import (
    CORPUS_JSON, HERE, IMAGE, WIDTH, WINDOWS, build_n1048_G, decode,
    differing_slots, encode, format_corpus, isomorphic, parse_results, sha,
)


def control():
    rule=dict(label='MONGEAN|s1|K37',K=WIDTH,stride=1,trigger=build_n1048_G('MONGEAN',1))
    for seed in range(1215201,1247969):
        rng=random.Random(seed)
        root=rng.sample(range(83),83)

        def draw(n):
            return [0 if rng.random()<0.16 else rng.randrange(1,WIDTH) for _ in range(n)]

        op,w,e,shared,gap=(draw(n) for n in (24,4,9,28,6))
        if w[0]==e[0]:
            continue
        a=shared[4:]+gap
        words=[op+w+shared+gap+a+a[:3]+draw(7),op+e+shared+draw(56)]
        rows,reads=map(list,zip(*(encode(root,word,rule['stride'],rule['trigger']) for word in words)))
        differences=differing_slots(reads)
        if [0,1] not in differences or any(q not in ([],[0],[0,1]) for q in differences):
            continue
        if not isomorphic(rows):
            continue
        assert [decode(root,r,rule['stride'],rule['trigger'])[0] for r in rows]==words
        return dict(rule=rule,root=root,seed=seed,rows=rows,words=words,differences=differences,
                    root_sha256=sha(bytes(root)))
    raise RuntimeError('No two-cell physical control in the fixed seed range')


def main():
    raw=CORPUS_JSON.read_bytes()
    full=json.loads(raw)['full']
    assert sum(map(len,full.values()))==1036
    base=(HERE/'result.json').read_bytes()
    parent=json.loads(base)
    limits=(HERE/'bound.json').read_bytes()
    bounds=json.loads(limits)
    assert bounds['input_sha256']==sha(base)
    assert parent['corpus_sha256']==bounds['corpus_sha256']==sha(raw)
    rules=[r['rule'] for r in parent['eyes']['records']
           if all(x['exhausted'] and x['max_observed']<=2 for x in bounds['trials'][r['rule']['label']].values())]
    assert len(rules)==3
    plant=control()
    native=(HERE/'c1rank.cpp').read_bytes()
    assert sha(native)==parent['code_sha256']
    out=dict(corpus_sha256=sha(raw),parent_sha256=sha(base),bound_sha256=sha(limits),
             solver_sha256=sha(native),source_sha256=sha(Path(__file__).read_bytes()),plant=plant)

    def save():
        (HERE/'two.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')

    save()
    with tempfile.TemporaryDirectory(prefix='eyes-two-') as folder:
        place=Path(folder)
        (place/'c1rank.cpp').write_bytes(native)

        def docker(command,timeout):
            return subprocess.run(['docker','run','--rm','--cpus=12','--mount',
                                   f'type=bind,source={place},target=/w','-w','/w',
                                   '--entrypoint',command[0],IMAGE,*map(str,command[1:])],
                                  capture_output=True,text=True,timeout=timeout,check=True).stdout.strip()

        docker(['g++','-std=c++17','-O3','-fopenmp','-Wall','c1rank.cpp','-o','c1rank'],50)

        def solve(label,rows,query,skip):
            input_data=format_corpus(*rows).encode()
            code=''.join(f"{i} {r['K']} {r['stride']} "+' '.join(map(str,r['trigger']))+'\n'
                         for i,r in enumerate(query)).encode()
            (place/'corpus').write_bytes(input_data)
            (place/'rules').write_bytes(code)
            summary=docker(['/w/c1rank','corpus','rules','output',1,1,250_000_000,65,
                           len(query),skip,skip],115)
            output=(place/'output').read_bytes()
            (HERE/(label+'.txt')).write_bytes(output)
            records=[]
            for rule,native in zip(query,parse_results(output.decode()),strict=True):
                rec=dict(rule=rule,native=native,skip=skip)
                if native['status']==1:
                    key=native['init_deck']
                    ranks,slots=map(list,zip(*(decode(key,row,rule['stride'],rule['trigger']) for row in rows)))
                    assert all(len(ranks[a])>=p+n and len(ranks[b])>=q+n and
                               ranks[a][p:p+n]==ranks[b][q:q+n] for a,p,b,q,n in WINDOWS)
                    differences=differing_slots(slots)
                    assert all(diff==list(range(len(diff))) and len(diff)<=skip for diff in differences)
                    rec.update(root_sha256=sha(bytes(key)),body_lengths=list(map(len,ranks)),
                               slot_differences=differences)
                records.append(rec)
            print(label,summary,flush=True)
            return dict(summary=summary,records=records,output_sha256=sha(output),
                        corpus_input_sha256=sha(input_data),rules_sha256=sha(code))

        out['control2']=solve('two_plant_skip2',plant['rows'],[plant['rule']],2)
        save()
        out['control1']=solve('two_plant_skip1',plant['rows'],[plant['rule']],1)
        save()
        if out['control2']['records'][0]['native']['status']==1:
            out['eyes']=solve('two_eyes_skip2',[full[k][1:] for k in ('W1','E2')],rules,2)
            save()


if __name__=='__main__':
    main()
