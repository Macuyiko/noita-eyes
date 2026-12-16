import gzip
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
PRIOR=BASE/'omit_prev_rank_transient'
CORPUS=HERE.parents[1]/'data/corpus.json'
sys.path.insert(0,str(PRIOR))
from audit import aligned, replay
from run import format_corpus


def sha(body):
    return hashlib.sha256(body).hexdigest()


def load(path):
    raw=path.read_bytes()
    return json.loads(raw),sha(raw)


def cuts_for(rows):
    spans=[]
    for row in rows:
        for c in set(row):
            first=row.index(c)
            last=len(row)-1-row[::-1].index(c)
            spans.append((first,last))
    return [d for d in range(len(rows[0])+1) if all(not (a<d<=b) for a,b in spans)]


def native_batch(receipt,label,rows,recipes,full=None):
    raw=(HERE/(label+'.txt')).read_bytes()
    assert sha(raw)==receipt['output_sha256']
    assert sha(format_corpus(*rows).encode())==receipt['corpus_input_sha256']
    rule_lines=[]
    observed={}
    for i,(line,record) in enumerate(zip(raw.decode().splitlines(),receipt['records'],strict=True)):
        name=record['label']
        recipe=recipes[name]
        rule_lines.append(f"{i} {recipe['K']} {recipe['stride']} "+' '.join(map(str,recipe['trigger']))+'\n')
        status=record['native']['status']
        fields=line.split()
        assert int(fields[0])==i and int(fields[1])==status
        assert int(fields[2])==record['native']['fork_surv']
        assert int(fields[3])==record['native']['nodes']
        assert float(fields[6])==record['native']['seconds']
        assert name not in observed
        observed[name]=status
        if status==1:
            root=list(map(int,fields[11:94]))
            assert root==record['native']['init_deck'] and sha(bytes(root))==record['root_sha256']
            physical=replay(rows,root,recipe)
            assert [len(t['word']) for t in physical]==record['body_lengths']
            assert aligned(physical,1)==record['slot_differences']
            if full is not None:
                assert {k:len(replay([row[1:]],root,recipe)[0]['word']) for k,row in full.items()}==record['all_nine_lengths']
        else:
            assert len(fields)==7 and status in (0,2)
    assert sha(''.join(rule_lines).encode())==receipt['rules_sha256']
    return observed


def main():
    corpus,corpus_hash=load(CORPUS)
    full=corpus['full']
    assert sum(map(len,full.values()))==1036
    result,result_hash=load(HERE/'result.json')
    old,old_hash=load(PRIOR/'result.json')
    bound,bound_hash=load(PRIOR/'bound.json')
    local,local_hash=load(HERE/'local.json')
    confirm,confirm_hash=load(HERE/'confirm.json')
    native,native_hash=load(HERE/'native.json')
    extra,extra_hash=load(HERE/'supplement.json')
    tail,tail_hash=load(PRIOR/'tail.json')
    assert all(item['corpus_sha256']==corpus_hash for item in (result,old,bound,local,confirm,native,extra,tail))
    assert result['prior_sha256']==native['prior_sha256']==old_hash
    assert result['prior_bounds_sha256']==bound_hash
    assert confirm['baseline_sha256']==local['prior_sha256']==native['bounds_sha256']==extra['bounds_sha256']==result_hash
    assert confirm['ref_sha256']==local_hash and extra['confirmation_sha256']==confirm_hash
    assert tail['history_sha256']==old_hash
    for field,file in ((result['code_sha256'],HERE/'cuts.py'),(result['engine_sha256'],PRIOR/'bound.py'),
                       (local['cpp_sha256'],HERE/'local.cpp'),(local['source_sha256'],HERE/'resolve_local.py'),
                       (confirm['runner_sha256'],HERE/'confirm.py'),(native['source_sha256'],HERE/'native_initial.py'),
                       (extra['source_sha256'],HERE/'supplement.py')):
        assert sha(file.read_bytes())==field
    assert confirm['code_sha256']==local['cpp_sha256']
    assert old['code_sha256']==native['solver_sha256']==extra['solver_sha256']==sha((PRIOR/'c1rank.cpp').read_bytes())
    assert sha((HERE/'local.txt').read_bytes())==local['native_output_sha256']
    assert sha((PRIOR/'tail_skip1.txt').read_bytes())==tail['output_sha256']
    windows={'H5':(full['W1'][29:57],full['E2'][34:62]),
             'W1S':(full['W1'][33:66],full['W1'][63:96])}
    for name,rows in windows.items():
        assert len(set(rows[0]))==len(set(rows[1]))==len(set(zip(*rows)))
        assert cuts_for(rows)==result['cuts'][name]
    catalogue={r['rule']['label']:r['rule'] for r in result['records']}
    assert len(catalogue)==len(result['records'])==1310
    assert Counter(r['K'] for r in catalogue.values())=={27:655,37:655}
    earlier=json.loads((BASE/'omit_prev_r3'/'part2_result.json').read_bytes())
    lines=gzip.decompress((BASE/'omit_prev_r3'/'part2_eyes_out.txt.gz').read_bytes()).decode().splitlines()
    assert len(lines)==len(catalogue)
    for i,(line,label) in enumerate(zip(lines,catalogue,strict=True)):
        r=line.split()
        assert int(r[0])==i
        q={x['label'] for x in earlier['eyes']['caps']}
        assert (int(r[1])==2)==(label in q)
    padded=(HERE/'confirm.txt').read_bytes()
    assert sha(padded)==confirm['output_sha256']
    rows_to_check=padded.decode().splitlines()
    assert confirm['status_counts']=={'0':2620} and len(rows_to_check)==2620
    compressed=[str(len(rows_to_check))]
    for i,(rule,(name,rows)) in enumerate((r,w) for r in catalogue.values() for w in windows.items()):
        index,status,depth,nodes,orientation=map(int,rows_to_check[i].split())
        threshold=next(d for d in result['cuts'][name] if d>1)
        assert index==i and status==0 and depth<threshold and nodes>0 and orientation==-1
        compressed.append(' '.join(map(str,(threshold,rule['K'],rule['stride'],*rule['trigger'],
                                            *rows[0][:threshold],*rows[1][:threshold]))))
    assert sha(('\n'.join(compressed)+'\n').encode())==confirm['input_sha256']
    frozen_cases={r['rule']['label']:r for r in old['eyes']['records']}
    carried={}
    for name in native['carried']:
        assert catalogue[name]==frozen_cases[name]['rule'] and frozen_cases[name]['skip']==1
        status=frozen_cases[name]['native']['status']
        assert status==0 and name not in carried
        carried[name]=status
    for name in native['unresolved_retries_skipped']:
        assert name==tail['records'][0]['rule']['label'] and tail['records'][0]['native']['status']==2
        carried[name]=2
    ctl=old['controls'][0]
    control_rule=native['control_rule']
    ctl_status=native_batch(native['control'],'control',ctl['rows'],{control_rule['label']:control_rule})
    assert list(ctl_status.values())==[1]
    body=[full[n][1:] for n in ('W1','E2')]
    live={}
    for block in native['batches']:
        statuses=native_batch(block,block['label'],body,catalogue,full)
        assert not live.keys() & statuses.keys()
        live.update(statuses)
    supplement=native_batch(extra,'supplement',body,catalogue,full)
    assert len(supplement)==18 and set(supplement)==set(native['longer'])
    assert not live.keys() & supplement.keys() and not ((live.keys() | supplement.keys()) & carried.keys())
    coverage=carried | live | supplement
    assert set(native['unrun']).isdisjoint(coverage)
    assert set(coverage) | set(native['unrun'])==set(catalogue)
    resumed={}
    implied={}
    unrun=native['unrun']
    resume_hash=None
    if (HERE/'resume.json').exists():
        resume,resume_hash=load(HERE/'resume.json')
        assert resume['initial_sha256']==native_hash and resume['supplement_sha256']==extra_hash
        assert resume['source_sha256']==sha((HERE/'native.py').read_bytes())
        assert resume['corpus_sha256']==corpus_hash and resume['solver_sha256']==old['code_sha256']
        assert list(native_batch(resume['control'],'resume_control',ctl['rows'],{
            control_rule['label']:control_rule}).values())==[1]
        for block in resume['batches']:
            statuses=native_batch(block,block['label'],body,catalogue,full)
            assert not resumed.keys() & statuses.keys() and set(statuses)<=set(unrun)
            resumed.update(statuses)
        coverage.update(resumed)
        for rule in resume['inferred']:
            narrow,wide=rule['narrow'],rule['wide']
            a,b=catalogue[narrow],catalogue[wide]
            assert a['K']==27 and b['K']==37
            assert (a['stride'],a['trigger'])==(b['stride'],b['trigger'])
            assert narrow in unrun and narrow not in resumed and narrow not in implied
            assert coverage[wide]==0
            implied[narrow]=0
        unrun=resume['unrun']
        coverage.update(implied)
        assert set(unrun).isdisjoint(coverage)
        assert set(coverage) | set(unrun)==set(catalogue)
    status_by_width={k:Counter(n for label,n in coverage.items() if catalogue[label]['K']==k) for k in (27,37)}
    audit=dict(corpus_sha256=corpus_hash,cut_result_sha256=result_hash,local_sha256=local_hash,
               confirm_sha256=confirm_hash,native_sha256=native_hash,supplement_sha256=extra_hash,
               tail_sha256=tail_hash,cut_counts={n:len(v) for n,v in result['cuts'].items()},
               tested_bounds=len(rows_to_check),carried=len(carried),native_tested=len(live),
               supplement=len(supplement),native_counts=dict(Counter(coverage.values())),
               resume_sha256=resume_hash,resumed=len(resumed),width_inferred=len(implied),
               width_counts={k:dict(v) for k,v in status_by_width.items()},
               unrun=unrun,capped=[label for label,status in coverage.items() if status==2])
    (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n',encoding='utf-8')
    print({k:v for k,v in audit.items() if k!='unrun'},flush=True)


if __name__=='__main__':
    main()
