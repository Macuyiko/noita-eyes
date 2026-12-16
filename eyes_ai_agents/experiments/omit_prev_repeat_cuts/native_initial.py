import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
PRIOR=BASE/'omit_prev_rank_transient'
sys.path.insert(0,str(PRIOR))
from audit import aligned, replay
from run import CORPUS_JSON, IMAGE, format_corpus, parse_results, sha


def main():
    raw=CORPUS_JSON.read_bytes()
    full=json.loads(raw)['full']
    assert sum(map(len,full.values()))==1036
    proof=(HERE/'result.json').read_bytes()
    previous=(PRIOR/'result.json').read_bytes()
    old,limits=map(json.loads,(previous,proof))
    assert old['corpus_sha256']==limits['corpus_sha256']==sha(raw)
    assert limits['prior_sha256']==sha(previous)
    solver=(PRIOR/'c1rank.cpp').read_bytes()
    assert old['code_sha256']==sha(solver)
    old_cases={item['rule']['label']:item for item in old['eyes']['records']}
    out=dict(corpus_sha256=sha(raw),bounds_sha256=sha(proof),prior_sha256=sha(previous),
             source_sha256=sha(Path(__file__).read_bytes()),solver_sha256=sha(solver),
             image=IMAGE,carried=[],unresolved_retries_skipped=[],longer=[],batches=[])
    queries=[]
    for entry in limits['records']:
        rule=entry['rule']
        label=rule['label']
        if any(max(d['cuts'])>1 for d in entry['bounds'].values()):
            out['longer'].append(label)
        elif label in old_cases:
            assert old_cases[label]['rule']==rule and old_cases[label]['skip']==1
            destination='carried' if old_cases[label]['native']['status']==0 else 'unresolved_retries_skipped'
            out[destination].append(label)
        else:
            queries.append(rule)
    queries.sort(key=lambda r:(-1 if r['stride']==1 else abs(r['stride']-37),r['stride'],r['K'],r['label']))
    out['unrun']=[r['label'] for r in queries]
    target=[full[name][1:] for name in ('W1','E2')]

    def save():
        name=HERE/'native.json'
        temp=name.with_suffix('.tmp')
        temp.write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
        temp.replace(name)

    with tempfile.TemporaryDirectory(prefix='omit-census-') as work:
        place=Path(work)
        (place/'c1rank.cpp').write_bytes(solver)

        def docker(command,timeout):
            return subprocess.run(['docker','run','--rm','--cpus=12','--mount',
                                   f'type=bind,source={place},target=/w','-w','/w',
                                   '--entrypoint',command[0],IMAGE,*map(str,command[1:])],
                                  capture_output=True,text=True,timeout=timeout,check=True).stdout.strip()

        docker(['g++','-std=c++17','-O3','-fopenmp','-Wall','c1rank.cpp','-o','c1rank'],50)

        def batch(label,rows,rules):
            formatted=format_corpus(*rows).encode()
            given=''.join(f"{i} {r['K']} {r['stride']} "+' '.join(map(str,r['trigger']))+'\n'
                          for i,r in enumerate(rules)).encode()
            (place/'corpus').write_bytes(formatted)
            (place/'rules').write_bytes(given)
            start=time.monotonic()
            summary=docker(['/w/c1rank','corpus','rules','out',1,1,150000000,25,
                            min(12,len(rules)),1,1],110)
            seconds=time.monotonic()-start
            output=(place/'out').read_bytes()
            (HERE/(label+'.txt')).write_bytes(output)
            records=[]
            for rule,p in zip(rules,parse_results(output.decode()),strict=True):
                q=dict(label=rule['label'],skip=1,native=p)
                if p['status']==1:
                    root=p['init_deck']
                    trace=replay(rows,root,rule)
                    q.update(root_sha256=sha(bytes(root)),body_lengths=[len(r['word']) for r in trace],
                             slot_differences=aligned(trace,1))
                    if label!='control':
                        names=list(full)
                        all_rows=[full[n][1:] for n in names]
                        q['all_nine_lengths']={n:len(r['word']) for n,r in zip(names,replay(all_rows,root,rule))}
                records.append(q)
            print(label,summary,f'{seconds:.1f}s',flush=True)
            return dict(label=label,summary=summary,seconds=seconds,records=records,
                        output_sha256=sha(output),corpus_input_sha256=sha(formatted),rules_sha256=sha(given))

        ctl=old['controls'][0]
        rule=ctl['relaxed']['records'][0]['rule']
        out['control_rule']=rule
        out['control']=batch('control',ctl['rows'],[rule])
        save()
        if out['control']['records'][0]['native']['status']!=1:
            return
        end=time.monotonic()+470
        for start in range(0,len(queries),32):
            if time.monotonic()>=end:
                break
            rules=queries[start:start+32]
            item=batch(f'batch_{start//32:02}',target,rules)
            out['batches'].append(item)
            del out['unrun'][:len(rules)]
            save()
            if any(q['native']['status']==1 and list(q['all_nine_lengths'].values())==
                   [len(r)-1 for r in full.values()] for q in item['records']):
                break


if __name__=='__main__':
    main()
