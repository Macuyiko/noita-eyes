import itertools
import json
import math
import runpy
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from ortools.sat.python import cp_model


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
CORPUS=ROOT/'data/corpus.json'
PRIOR=HERE.parent/'three_slot_source_returns'
LOCAL=HERE.parent/'three_slot_local_words/run.py'
TOOLS=runpy.run_path(str(LOCAL))
BASE=runpy.run_path(str(PRIOR/'run.py'))
sha=BASE['sha']
pattern=TOOLS['pattern']


def refinements(chars):
    used=defaultdict(list)
    out=[]
    def visit(t,new):
        if t==len(chars):
            yield tuple(out)
            return
        sym=chars[t]
        for code in list(used[sym])+[new]:
            fresh=code==new
            if fresh:
                used[sym].append(code)
            out.append(code)
            yield from visit(t+1,new+fresh)
            out.pop()
            if fresh:
                used[sym].pop()
    yield from visit(0,0)


def windows(row):
    used=set()
    for a,b in BASE['returns'](row):
        if b-a>4:
            continue
        for t in range(max(0,b-5),min(a,len(row)-6)+1):
            if t not in used:
                used.add(t)
                yield t,pattern(row[t:t+6])


def local_catalogue(cases):
    requests=defaultdict(set)
    refin={}
    for case in cases:
        chars=case['text']
        for i,target in case['windows']:
            form=pattern(chars[i:i+6])
            key=(target,form)
            if key in refin:
                continue
            words=[r for r in refinements(form) if TOOLS['has_support'](r,target)]
            assert all(max(r)<5 for r in words)
            refin[key]=words
            for r in words:
                requests[r].add(target)
    results={}
    # One exact chart census per code word, shared across all target motifs.
    for r,targets in sorted(requests.items()):
        pending=set(targets)
        found={}
        tests=0
        for chart in TOOLS['charts'](max(r)+1):
            tests+=1
            output=TOOLS['encrypt'](r,chart)
            if output in pending:
                assert TOOLS['embeds_in_full'](r,chart)==output
                found[output]=chart
                pending.remove(output)
                if not pending:
                    break
        results[r]=dict(word=r,targets=[dict(pattern=t,key=found.get(t)) for t in sorted(targets)],tests=tests)
    lookup={(target,form):[r for r in words if any(tuple(x['pattern'])==target and x['key'] is not None
                                                   for x in results[r]['targets'])]
            for (target,form),words in refin.items()}
    return list(results.values()),lookup


def component_stats(chars,row):
    net=defaultdict(set)
    for c,o in zip(chars,row):
        a,b=(False,c),(True,o)
        net[a].add(b)
        net[b].add(a)
    sizes=[]
    while net:
        frontier=[next(iter(net))]
        card_count=0
        while frontier:
            z=frontier.pop()
            if z not in net:
                continue
            frontier.extend(net.pop(z))
            card_count+=z[0]
        sizes.append(card_count)
    return sorted(sizes)


def alias_floor(chars,row):
    d=len(set(chars))
    h=sum(c//2 for c in component_stats(chars,row))
    lower=max(0,(h-d+1)//2,math.ceil(len(set(row))/3)-d)
    return lower,h


def solve(case,lookup):
    chars,row=case['text'],case['row']
    locations=defaultdict(list)
    for i,c in enumerate(chars):
        locations[c].append(i)
    d=len(locations)
    low,h=alias_floor(chars,row)
    summary=dict(distinct=d,coarse_component_bound=h,alias_floor=low,windows=len(case['windows']))
    if d+low>41:
        return dict(**summary,status='CAPACITY')
    modes=[]
    for i,target in case['windows']:
        form=pattern(chars[i:i+6])
        accepted=lookup[target,form]
        if not accepted:
            return dict(**summary,status='LOCAL',local=dict(raw=i+3,word=form,cipher=target))
        modes.append((i,form,accepted))
    cp=cp_model.CpModel()
    code=[None]*len(chars)
    maximum=[]
    for group in locations.values():
        cap=min(len(group)-1,41-d)
        for i in group:
            code[i]=cp.new_int_var(0,cap,f'a{i}')
        cp.add(code[group[0]]==0)
        m=code[group[0]]
        for i in group[1:]:
            cp.add(code[i]<=m+1)
            after=cp.new_int_var(0,cap,f'm{i}')
            cp.add_max_equality(after,[m,code[i]])
            m=after
        maximum.append(m)
    budget=sum(maximum)
    cp.add_linear_constraint(budget,low,41-d)
    equal={}

    def bit(a,b):
        a,b=min(a,b),max(a,b)
        assert chars[a]==chars[b]
        if (a,b) not in equal:
            q=cp.new_bool_var(f'e{a}_{b}')
            cp.add(code[a]==code[b]).only_enforce_if(q)
            cp.add(code[a]!=code[b]).only_enforce_if(~q)
            equal[a,b]=q
        return equal[a,b]

    for a,b in BASE['returns'](row):
        cp.add_bool_or([bit(a,i) for i in range(a+1,b) if chars[a]==chars[i]]+
                       [bit(b,i) for i in range(a+1,b) if chars[b]==chars[i]])
    for i,form,accepted in modes:
        pairs=[(a,b) for a,b in itertools.combinations(range(6),2) if form[a]==form[b]]
        response={tuple(int(w[a]==w[b]) for a,b in pairs) for w in accepted}
        if pairs:
            cp.add_allowed_assignments([bit(i+a,i+b) for a,b in pairs],sorted(response))
    cp.minimize(budget)
    solver=cp_model.CpSolver()
    solver.parameters.max_time_in_seconds=3
    solver.parameters.num_search_workers=1
    solver.parameters.random_seed=1199
    status=solver.solve(cp)
    result=dict(**summary,status=solver.status_name(status),seconds=solver.wall_time,eq_vars=len(equal))
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        word=pattern([(u,solver.value(v)) for u,v in zip(chars,code)])
        count=len(set(word))
        assert count<=41
        assert TOOLS['has_support'](word,pattern(row))
        assert all(pattern(word[i:i+6]) in allowed for i,_,allowed in modes)
        # Canonicalizing unused code numbers can only remove holes in a feasible assignment.
        if status==cp_model.OPTIMAL:
            assert count==round(solver.objective_value)+d
        result.update(codes=count,word=word,objective=solver.objective_value,best_bound=solver.best_objective_bound)
    return result


def prepare():
    file=CORPUS.read_bytes()
    ct=json.loads(file)
    first=(PRIOR/'result.json').read_bytes()
    old=json.loads(first)
    assert sha(file)==old['corpus_sha256'] and sum(map(len,ct['full'].values()))==1036
    assert old['code_sha256']==sha((PRIOR/'run.py').read_bytes())
    cases=[]
    for rec in old['cases']:
        frame=next(f for f in rec['frames'] if f['raw']==3)
        raw=(ROOT/rec['path']).read_bytes()
        assert sha(raw)==rec['source_sha256']
        text=dict(BASE['profiles'](BASE['body'](raw)))[rec['profile']]
        assert sha(text.encode())==rec['normalized_sha256']
        code,_=BASE['arrays'](text)
        for name in ct['names']:
            row=ct['full'][name][3:]
            offsets,_=BASE['filter_returns'](code,row)
            assert BASE['record_offsets'](offsets)==frame['panels'][name]['after_returns']
            for i in map(int,offsets):
                cases.append(dict(kind='source',panel=name,book=rec['book'],profile=rec['profile'],
                                  offset=i,text=text[i:i+len(row)],row=row,windows=list(windows(row))))
    assert len(cases)==536
    keyfile=ROOT/'experiments/three_slot_joint_partition/all_93.json'
    key=json.loads(keyfile.read_bytes())
    for name in ct['names']:
        row=ct['full'][name][3:]
        actual=key['panels'][name]
        codes=actual['word'][3:]
        assert BASE['physical'](key['recipe'],actual['deck'],actual['word'])==ct['full'][name]
        # Each consecutive pair of code meanings merges, without changing the code sequence.
        text=''.join(chr(65+(c//2)) for c in codes)
        cases.append(dict(kind='control',panel=name,text=text,truth=codes,row=row,windows=list(windows(row))))
    return cases,sha(first),sha(file),sha(keyfile.read_bytes())


def work(spec):
    case,lookup=spec
    outcome=solve(case,lookup)
    meta={k:case[k] for k in ('kind','panel','book','profile','offset') if k in case}
    if case['kind']=='control':
        truth=case['truth']
        assert case['text'].count(' ')==0 and len(set(truth))<=41
        for at,ciph in case['windows']:
            c=pattern(case['text'][at:at+6])
            assert pattern(truth[at:at+6]) in lookup[ciph,c]
        assert len(set(truth))-len(set(case['text']))>=outcome['alias_floor']
        assert outcome['status'] in ('OPTIMAL','FEASIBLE') and outcome['codes']<=len(set(truth))
        meta['true_codes']=len(set(truth))
    return dict(**meta,**outcome,text_sha256=sha(case['text'].encode()))


def tiny():
    count=0
    for chars in TOOLS['words'](5):
        oracle={w for w in TOOLS['words'](5) if all(w[a]!=w[b] or chars[a]==chars[b]
                                                  for a,b in itertools.combinations(range(5),2))}
        assert set(refinements(chars))==oracle
        count+=1
    return count


def main():
    cases,source,ct,witness=prepare()
    catalogue,allowed=local_catalogue(cases)
    output=dict(corpus_sha256=ct,code_sha256=sha(Path(__file__).read_bytes()),source_sha256=source,
                witness_sha256=witness,local_sha256=sha(LOCAL.read_bytes()),tiny=tiny(),catalogue=catalogue,cases=[])
    with ProcessPoolExecutor(max_workers=8) as p:
        output['cases'].extend(p.map(work,[(d,allowed) for d in cases],chunksize=8))
    (HERE/'result.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')
    from collections import Counter
    print('Catalogue',len(catalogue),sum(r['tests'] for r in catalogue),flush=True)
    print(Counter((r['kind'],r['status']) for r in output['cases']),flush=True)


if __name__=='__main__':
    main()
