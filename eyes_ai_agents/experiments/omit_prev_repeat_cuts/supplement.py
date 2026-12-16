import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE=Path(__file__).resolve().parent
PRIOR=HERE.parent/'omit_prev_rank_transient'
sys.path.insert(0,str(PRIOR))
from audit import aligned, replay
from run import CORPUS_JSON, IMAGE, format_corpus, parse_results, sha


def main():
    raw=CORPUS_JSON.read_bytes()
    full=json.loads(raw)['full']
    assert sum(map(len,full.values()))==1036
    limit_bytes=(HERE/'result.json').read_bytes()
    verified_bytes=(HERE/'confirm.json').read_bytes()
    limits,verified=map(json.loads,(limit_bytes,verified_bytes))
    assert verified['baseline_sha256']==sha(limit_bytes)
    assert verified['corpus_sha256']==limits['corpus_sha256']==sha(raw)
    assert verified['status_counts']=={'0':2620}
    rules=[r['rule'] for r in limits['records'] if any(not p['complete'] for p in r['bounds'].values())]
    assert len(rules)==18
    rows=[full[n][1:] for n in ('W1','E2')]
    body=format_corpus(*rows).encode()
    given=''.join(f"{i} {r['K']} {r['stride']} "+' '.join(map(str,r['trigger']))+'\n'
                  for i,r in enumerate(rules)).encode()
    solver=(PRIOR/'c1rank.cpp').read_bytes()
    with tempfile.TemporaryDirectory(prefix='eyes-cut-extra-') as work:
        path=Path(work)
        (path/'c1rank.cpp').write_bytes(solver)
        (path/'corpus').write_bytes(body)
        (path/'rules').write_bytes(given)

        def docker(args,timeout):
            return subprocess.run(['docker','run','--rm','--cpus=8','--mount',
                                   f'type=bind,source={path},target=/w','-w','/w',
                                   '--entrypoint',args[0],IMAGE,*map(str,args[1:])],
                                  capture_output=True,text=True,timeout=timeout,check=True).stdout.strip()

        docker(['g++','-std=c++17','-O3','-fopenmp','-Wall','c1rank.cpp','-o','c1rank'],50)
        summary=docker(['/w/c1rank','corpus','rules','out',1,1,150000000,25,8,1,1],110)
        output=(path/'out').read_bytes()
    (HERE/'supplement.txt').write_bytes(output)
    records=[]
    for rule,p in zip(rules,parse_results(output.decode()),strict=True):
        test=dict(label=rule['label'],native=p,skip=1)
        if p['status']==1:
            root=p['init_deck']
            trace=replay(rows,root,rule)
            names=list(full)
            all_rows=[full[n][1:] for n in names]
            test.update(root_sha256=sha(bytes(root)),body_lengths=[len(r['word']) for r in trace],
                        slot_differences=aligned(trace,1),
                        all_nine_lengths={n:len(r['word']) for n,r in zip(names,replay(all_rows,root,rule))})
        records.append(test)
    rec=dict(corpus_sha256=sha(raw),bounds_sha256=sha(limit_bytes),confirmation_sha256=sha(verified_bytes),
             solver_sha256=sha(solver),source_sha256=sha(Path(__file__).read_bytes()),
             corpus_input_sha256=sha(body),rules_sha256=sha(given),output_sha256=sha(output),
             summary=summary,records=records)
    (HERE/'supplement.json').write_text(json.dumps(rec,indent=2)+'\n',encoding='utf-8')
    print(summary,flush=True)


if __name__=='__main__':
    main()
