import json
import random
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
TRANSIENT=BASE/'omit_prev_rank_transient'
CUTS=BASE/'omit_prev_repeat_cuts'
sys.path.append(str(CUTS))
sys.path.insert(0,str(TRANSIENT))
from audit import replay
from run import (
    CORPUS_JSON, IMAGE, OPS_BIN, OPS_JSON, WINDOWS, build_n1048_G, compose,
    differing_slots, encode, format_corpus, isomorphic, parse_results, rot, sha,
)
from resolve_local import trace as local_trace


def rules(width):
    blob=OPS_BIN.read_bytes()
    meta=json.loads(OPS_JSON.read_text())
    names={name:list(blob[i*83:(i+1)*83]) for i,name in enumerate(meta['names'][:meta['ncore']])}
    piles=[j for residue in range(3) for j in range(residue,83,3)]
    found=[]
    for s in (1,37):
        a=rot(s)
        choices=[(label,build_n1048_G(label,s)) for label in ('REV_TAIL','FARO82','MONGEAN','INV83')]
        choices.extend([
            ('faro41t_post',compose(a,names['faro 41 top'])),
            ('milk_a_post',compose(a,names['milk a'])),
            ('rev_K_post',compose(a,list(range(width-1,-1,-1))+list(range(width,83)))),
            ('piles3_post',compose(a,piles)),
        ])
        seen=set()
        for name,trigger in choices:
            if compose(a,trigger)==compose(trigger,a) or tuple(trigger) in seen:
                continue
            seen.add(tuple(trigger))
            found.append(dict(label=f'{name}|s{s}|K{width}',K=width,stride=s,trigger=trigger))
    assert len(found)==15
    return found


def plant(rule,start):
    width=rule['K']
    for seed in range(start,start+8192):
        rng=random.Random(seed)
        root=rng.sample(range(83),83)
        def draw(length):
            return [0 if rng.random()<0.16 else rng.randrange(1,width) for _ in range(length)]
        common,w,e,rank_run,gap=(draw(n) for n in (24,4,9,28,6))
        if w[0]==e[0]:
            continue
        repeated=rank_run[4:]+gap
        words=[common+w+rank_run+gap+repeated+repeated[:3]+draw(7),common+e+rank_run+draw(56)]
        rows,slots=map(list,zip(*(encode(root,word,rule['stride'],rule['trigger']) for word in words)))
        differences=differing_slots(slots)
        if any(d not in ([],[0]) for d in differences) or not isomorphic(rows):
            continue
        if max(max(w[:61]) for w in words)<width-2:
            continue
        assert [r['word'] for r in replay(rows,root,rule)]==words
        return dict(rule=rule,seed=seed,rows=rows,words=words,root=root,
                    root_sha256=sha(bytes(root)),known_slot_differences=differences)
    raise RuntimeError('No physical wide control in the fixed seed range')


def verified(rows,rule,response,skips):
    record=dict(rule=rule,allowances=skips,native=response)
    if response['status']==1:
        root=response['init_deck']
        physical=replay(rows,root,rule)
        words=[x['word'] for x in physical]
        assert all(len(words[a])>=p+n and len(words[b])>=q+n and
                   words[a][p:p+n]==words[b][q:q+n] for a,p,b,q,n in WINDOWS)
        differences=differing_slots([x['slots'] for x in physical])
        for d,limit in zip(differences,skips):
            assert d==list(range(len(d))) and len(d)<=limit
        record.update(root_sha256=sha(bytes(root)),body_lengths=list(map(len,words)),
                      slot_differences=differences)
    return record


def main():
    balanced=sys.argv[1:]==['--forks']
    refined=balanced or sys.argv[1:]==['--refined']
    assert refined or not sys.argv[1:]
    prior_wide=(HERE/'result.json').read_bytes() if refined else None
    restored=json.loads(prior_wide) if refined else None
    if refined:
        assert restored['runner_sha256']==sha((HERE/'run_initial.py').read_bytes())
    corpus=CORPUS_JSON.read_bytes()
    full=json.loads(corpus)['full']
    assert sum(map(len,full.values()))==1036
    inherited=(CUTS/'result.json').read_bytes()
    prior_local=(CUTS/'confirm.json').read_bytes()
    prior=json.loads(prior_local)
    assert prior['corpus_sha256']==sha(corpus) and prior['baseline_sha256']==sha(inherited)
    bound_src=(CUTS/'local.cpp').read_bytes()
    solver_path=HERE/'c1fork.cpp' if balanced else HERE/'c1schedule.cpp' if refined else TRANSIENT/'c1rank.cpp'
    solver_src=solver_path.read_bytes()
    assert prior['code_sha256']==sha(bound_src)
    by_width={k:rules(k) for k in (82,63)}
    catalogue=[r for rset in by_width.values() for r in rset]
    source=json.loads(inherited)
    pos_rule=next(row['rule'] for row in source['records'] if row['rule']['label']=='REV_TAIL|s1|K37')
    pos=local_trace(pos_rule,[0]*19,1)
    local_rules=[dict(rule=pos_rule,window='control',rows=pos)]
    windows={'H5':(full['W1'][29:57],full['E2'][34:62]),
             'W1S':(full['W1'][33:66],full['W1'][63:96])}
    for r in catalogue:
        for name,rows in windows.items():
            d=next(c for c in source['cuts'][name] if c>1)
            local_rules.append(dict(rule=r,window=name,rows=[row[:d] for row in rows]))
    out=dict(corpus_sha256=sha(corpus),local_sha256=sha(bound_src),solver_sha256=sha(solver_src),
             runner_sha256=sha(Path(__file__).read_bytes()),prior_sha256=sha(inherited),
             prior_local_sha256=sha(prior_local),ops_sha256=sha(OPS_BIN.read_bytes()),
             ops_meta_sha256=sha(OPS_JSON.read_bytes()),image=IMAGE,local=local_rules,
             plants=[],batches=[],inferred=[],unrun=[r['label'] for r in catalogue])
    prefix='forks_' if balanced else 'refined_' if refined else ''
    if refined:
        out['initial_sha256']=sha(prior_wide)

    def save():
        dest=HERE/('forks.json' if balanced else 'refined.json' if refined else 'result.json')
        temp=dest.with_suffix('.tmp')
        temp.write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
        temp.replace(dest)

    with tempfile.TemporaryDirectory(prefix='eyes-wide-') as work:
        path=Path(work)
        (path/'local.cpp').write_bytes(bound_src)
        (path/'c1rank.cpp').write_bytes(solver_src)

        def docker(args,cap):
            return subprocess.run(['docker','run','--rm','--cpus=12','--mount',
                                   f'type=bind,source={path},target=/w','-w','/w',
                                   '--entrypoint',args[0],IMAGE,*map(str,args[1:])],
                                  capture_output=True,timeout=cap,check=True,text=True).stdout.strip()

        for stem in ('local','c1rank'):
            docker(['g++','-std=c++17','-O3','-fopenmp','-Wall',stem+'.cpp','-o',stem],50)
        lines=[str(len(local_rules))]
        for rec in local_rules:
            r=rec['rule']
            a,b=rec['rows']
            lines.append(' '.join(map(str,(len(a),r['K'],r['stride'],*r['trigger'],*a,*b))))
        given=('\n'.join(lines)+'\n').encode()
        (path/'local_in').write_bytes(given)
        docker(['/w/local','local_in','local_out'],100)
        payload=(path/'local_out').read_bytes()
        (HERE/(prefix+'local.txt')).write_bytes(payload)
        out.update(local_input_sha256=sha(given),local_output_sha256=sha(payload))
        for i,(line,rec) in enumerate(zip(payload.decode().splitlines(),local_rules,strict=True)):
            number,status,depth,nodes,orientation,*word=map(int,line.split())
            assert number==i
            if status==1:
                proof=local_trace(rec['rule'],word,orientation)
                assert all(len(a)==len(b)==depth and len(set(a))==len(set(b))==len(set(zip(a,b)))
                           for a,b in zip(proof,rec['rows']))
            rec.update(status=status,depth=depth,nodes=nodes,orientation=orientation,witness=word)
        assert local_rules[0]['status']==1
        print('local', {code:sum(rec['status']==code for rec in local_rules[1:]) for code in (0,1,2)},flush=True)
        modes=defaultdict(list)
        for rec in local_rules[1:]:
            modes[rec['rule']['label']].append(1 if rec['status']==0 else len(windows[rec['window']][0]))
        save()

        def batch(label,rows,group,allowances,budget=50):
            label=prefix+label
            formatted=format_corpus(*rows).encode()
            given=''.join(f"{i} {r['K']} {r['stride']} "+' '.join(map(str,r['trigger']))+'\n'
                          for i,r in enumerate(group)).encode()
            (path/'corpus').write_bytes(formatted)
            (path/'rules').write_bytes(given)
            summary=docker(['/w/c1rank','corpus','rules','output',1,1,200_000_000,budget,
                            min(12,len(group)),*allowances],180)
            data=(path/'output').read_bytes()
            (HERE/(label+'.txt')).write_bytes(data)
            records=[verified(rows,rule,r,allowances)
                     for rule,r in zip(group,parse_results(data.decode()),strict=True)]
            print(label,summary,flush=True)
            return dict(label=label,summary=summary,records=records,input_sha256=sha(formatted),budget=budget,
                        rule_sha256=sha(given),output_sha256=sha(data))

        eyes=[full[n][1:] for n in ('W1','E2')]
        closed={}
        if refined:
            control_source=(TRANSIENT/'result.json').read_bytes()
            old=json.loads(control_source)
            assert old['corpus_sha256']==sha(corpus)
            control=old['controls'][0]
            check=control['relaxed']['records'][0]['rule']
            gate=batch('small_control',control['rows'],[check],[1,1],30)
            out.update(small_control_sha256=sha(control_source),small_control=gate)
            save()
            if gate['records'][0]['native']['status']!=1:
                return
        for width,rset in by_width.items():
            reference=next(r for r in rset if r['label']==f'FARO82|s37|K{width}')
            positive=plant(reference,1217000+width)
            if refined:
                assert positive=={k:v for k,v in next(p for p in restored['plants'] if p['rule']['K']==width).items() if k!='run'}
            budget=75 if balanced else 70 if refined else 50
            positive['run']=batch(f'plant{width}',positive['rows'],[reference],[1,1],budget)
            out['plants'].append(positive)
            save()
            if positive['run']['records'][0]['native']['status']!=1:
                continue
            groups=defaultdict(list)
            for rule in rset:
                key=(rule['stride'],tuple(rule['trigger']))
                if key in closed:
                    out['inferred'].append(dict(narrow=rule['label'],wide=closed[key]))
                    out['unrun'].remove(rule['label'])
                else:
                    groups[tuple(modes[rule['label']])].append(rule)
            for j,(allowances,group) in enumerate(sorted(groups.items())):
                item=batch(f'eyes{width}_{j}',eyes,group,list(allowances),75 if balanced else 55 if refined else 50)
                out['batches'].append(item)
                for result in item['records']:
                    rule=result['rule']
                    label=rule['label']
                    out['unrun'].remove(label)
                    st=result['native']['status']
                    if st==0:
                        closed[rule['stride'],tuple(rule['trigger'])]=label
                    if st==1:
                        root=result['native']['init_deck']
                        result['all_nine_lengths']={name:len(replay([row[1:]],root,rule)[0]['word'])
                                                    for name,row in full.items()}
                save()


if __name__=='__main__':
    main()
