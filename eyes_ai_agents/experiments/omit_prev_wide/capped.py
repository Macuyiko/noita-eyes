import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
sys.path.insert(0,str(BASE/'omit_prev_rank_transient'))
from run import CORPUS_JSON, IMAGE, format_corpus, parse_results, sha
sys.path.insert(0,str(HERE))
from run_wide import verified


def main():
    raw=CORPUS_JSON.read_bytes()
    full=json.loads(raw)['full']
    assert sum(map(len,full.values()))==1036
    prior=(BASE/'omit_prev_repeat_cuts'/'audit.json').read_bytes()
    catalogue=(BASE/'omit_prev_repeat_cuts'/'result.json').read_bytes()
    refined=(HERE/'refined.json').read_bytes()
    evidence,book,method=map(json.loads,(prior,catalogue,refined))
    assert all(d['corpus_sha256']==sha(raw) for d in (evidence,book,method))
    assert evidence['cut_result_sha256']==sha(catalogue)
    assert method['small_control']['records'][0]['native']['status']==1
    lookup={r['rule']['label']:r['rule'] for r in book['records']}
    rules=[lookup[label] for label in evidence['capped']]
    assert len(rules)==3 and all(r['K']==37 for r in rules)
    source=(HERE/'c1schedule.cpp').read_bytes()
    assert method['solver_sha256']==sha(source)
    rows=[full[name][1:] for name in ('W1','E2')]
    formatted=format_corpus(*rows).encode()
    query=''.join(f"{i} {rule['K']} {rule['stride']} "+' '.join(map(str,rule['trigger']))+'\n'
                  for i,rule in enumerate(rules)).encode()
    with tempfile.TemporaryDirectory(prefix='eyes-narrow-schedule-') as work:
        place=Path(work)
        (place/'c1schedule.cpp').write_bytes(source)
        (place/'corpus').write_bytes(formatted)
        (place/'rules').write_bytes(query)

        def run(args,timeout):
            return subprocess.run(['docker','run','--rm','--cpus=3','--mount',
                                   f'type=bind,source={place},target=/w','-w','/w',
                                   '--entrypoint',args[0],IMAGE,*map(str,args[1:])],
                                  capture_output=True,text=True,timeout=timeout,check=True).stdout.strip()

        run(['g++','-std=c++17','-O3','-fopenmp','-Wall','c1schedule.cpp','-o','schedule'],50)
        summary=run(['/w/schedule','corpus','rules','out',1,1,200_000_000,100,3,1,1],150)
        output=(place/'out').read_bytes()
    (HERE/'capped37.txt').write_bytes(output)
    records=[verified(rows,rule,native,[1,1])
             for rule,native in zip(rules,parse_results(output.decode()),strict=True)]
    rec=dict(label='capped37',corpus_sha256=sha(raw),input_sha256=sha(formatted),rule_sha256=sha(query),
             output_sha256=sha(output),prior_sha256=sha(prior),catalogue_sha256=sha(catalogue),
             solver_sha256=sha(source),refined_sha256=sha(refined),source_sha256=sha(Path(__file__).read_bytes()),
             records=records,budget=100,summary=summary)
    (HERE/'capped37.json').write_text(json.dumps(rec,indent=2)+'\n',encoding='utf-8')
    print(summary,[(q['rule']['label'],q['native']['status'],q['native']['seconds']) for q in records],flush=True)


if __name__=='__main__':
    main()
