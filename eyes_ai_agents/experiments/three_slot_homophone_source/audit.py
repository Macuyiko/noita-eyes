import itertools
import json
import random
import re
from collections import Counter, defaultdict
from pathlib import Path

from core import case_key, lookup, run_single
from repair import IDs, solve, splits
from run import BASE, CORPUS, HERE, LOCAL, PRIOR, ROOT, TOOLS, alias_floor, pattern, prepare, sha


def output_pattern(recipe,word):
    row=list(range(3*len(recipe)))
    result=[]
    for actor in word:
        a,b,c=2*actor,2*actor+1,recipe[actor]
        result.append(row[a])
        new=row.copy()
        for u,v in ((a,b),(b,c),(c,a)):
            new[v]=row[u]
        row=new
    return tuple(IDs(result))


def full_replay(spec,row,word=None):
    deck=list(spec['deck'])
    assert sorted(deck)==list(range(83))
    recipe=spec['recipe']
    assert len(recipe)==41
    for u in range(41):
        path=set()
        while recipe[u]:
            assert u not in path
            path.add(u)
            u=(recipe[u]-1)//2
    produced=[]
    for u in (spec['word'] if word is None else word):
        h,t,z=2*u+1,2*u+2,recipe[u]
        produced.append(deck[h])
        head,tail,slot=deck[h],deck[t],deck[z]
        deck[h]=slot
        deck[t]=head
        deck[z]=tail
    assert produced==row


def respects(text,word):
    table={}
    assert len(text)==len(word)
    return all(table.setdefault(u,c)==c for c,u in zip(text,word))


def constraint(case,word,desc,allowed):
    a,b=desc['start']-3,desc['stop']-3
    if desc['kind']=='local':
        cipher=tuple(IDs(case['row'][a:b]))
        assert cipher==tuple(desc['cipher'])
        return tuple(IDs(word[a:b])) in allowed[cipher]
    assert case['row'][a]==case['row'][b-1] and case['row'][a] not in case['row'][a+1:b-1]
    return any(u in (word[a],word[b-1]) for u in word[a+1:b-1])


def audit_source(bundle,core):
    universe,past,corpus,witness=prepare()
    by_key={case_key(c):c for c in universe}
    assert bundle['source_sha256']==past and bundle['corpus_sha256']==corpus and bundle['witness_sha256']==witness
    assert bundle['local_sha256']==sha(LOCAL.read_bytes()) and bundle['tiny']==52
    checks=0
    for row in bundle['catalogue']:
        codes=row['word']
        start={tuple(t['pattern']):t['key'] for t in row['targets']}
        found={}
        pending=set(start)
        for c in TOOLS['charts'](1+max(codes)):
            checks+=1
            got=output_pattern(c,codes)
            if got in pending:
                found[got]=c
                pending.remove(got)
                if not pending:
                    break
        for target,key in start.items():
            assert (key is None)==(target in pending)
            if key is not None:
                assert output_pattern(key,codes)==target and list(found[target])==key
    assert checks==sum(x['tests'] for x in bundle['catalogue'])
    allow=lookup(bundle['catalogue'])
    stats=Counter()
    bounds=Counter()
    for solved in bundle['cases']:
        case=by_key[case_key(solved)]
        txt,row=case['text'],case['row']
        assert solved['text_sha256']==sha(txt.encode())
        assert solved['distinct']==len(set(txt))
        floor,h=alias_floor(txt,row)
        assert (floor,h)==(solved['alias_floor'],solved['coarse_component_bound'])
        stats[solved['kind'],solved['status']]+=1
        if solved['status']=='OPTIMAL':
            word=solved['word']
            assert respects(txt,word) and len(set(word))==solved['codes']<=41
            extra=len(set(word))-len(set(txt))
            assert extra>=floor and extra==solved['best_bound']==solved['objective']
            for a,b in BASE['returns'](row):
                assert word[a] in word[a+1:b] or word[b] in word[a+1:b]
            for a,target in case['windows']:
                assert tuple(IDs(word[a:a+6])) in allow[target]
            if solved['kind']=='source':
                bounds[extra]+=1
        if solved['kind']=='control':
            assert respects(txt,case['truth']) and solved['codes']<=len(set(case['truth']))==solved['true_codes']
            for a,target in case['windows']:
                assert tuple(IDs(case['truth'][a:a+6])) in allow[target]
    cores=[]
    for rec in core['cases']:
        key=tuple(rec['key'])
        case=by_key[key]
        redone=run_single(case,allow,key[0]=='control')
        assert redone['sat']==rec['sat']==(key[0]=='control')
        if rec['sat']:
            continue
        assert all(d['sat'] is True for d in rec['deletions'])
        for drop in rec['deletions']:
            word=drop['word']
            assert respects(case['text'],word)
            assert all(constraint(case,word,c,allow) for c in rec['core'] if c!=drop['omitted'])
        cores.append(len(rec['core']))
    first=core['cases'][0]
    case=by_key[tuple(first['key'])]
    edges=[]
    for ob in first['core']:
        a,b=ob['start']-3,ob['stop']-4
        if ob['kind']=='return':
            matches=[(a+3,t+3) for t in range(a+1,b) if case['text'][a]==case['text'][t]]
            matches +=[(t+3,b+3) for t in range(a+1,b) if case['text'][b]==case['text'][t]]
            assert len(matches)==1
            edges+=matches
        else:
            win=ob
    assert sorted(edges)==[(72,74),(73,75)]
    a,b=win['start']-3,win['stop']-3
    words=[w for w in allow[tuple(win['cipher'])] if respects(case['text'][a:b],w)]
    assert len(words)==3 and not any(all(w[x-win['start']]==w[y-win['start']] for x,y in edges) for w in words)
    return dict(counts={':'.join(i):v for i,v in stats.items()},aliases=dict(bounds),
                local_trials=checks,cores=cores,first_core_equalities=edges)


def log_status(item):
    if 'log' not in item:
        assert item['status']=='ENDPOINT'
        return
    file=(HERE/item['log']).read_bytes()
    assert sha(file)==item['log_sha256']
    assert re.search(r'^status: '+item['status']+r'\s*$',file.decode(),re.M)


def audit_physical(first,whole,fragments):
    ct=json.loads(CORPUS.read_bytes())
    full=ct['full']['E5']
    frozen=(ROOT/BASE['BOOKS']['kjv']).read_bytes()
    assert sha(frozen)==first['source_sha256']
    text=dict(BASE['profiles'](BASE['body'](frozen)))['visible']
    source=lambda a,b:text[2541053+a:2541053+b]
    a,b=first['interval']
    core=source(a,b)
    opts=sorted(splits(core),key=lambda v:(len(v[1]),v[1],v[0]))
    scan=[*first['cases'],*whole['remaining']]
    assert len(opts)==len(scan)==35
    accepted=[]
    for example,(letter,sites,word) in zip(scan,opts):
        assert example['character']==letter and example['raw_sites']==[t+a for t in sites]
        assert example['word']==word and respects(core,word) and len(set(word))==len(set(core))+1
        log_status(example)
        if 'recipe' in example:
            full_replay(example,full[a:b])
            accepted.append([letter,[a+t-3 for t in sites]])
        elif example['status']=='ENDPOINT':
            assert any(word[x] not in word[x+1:y] and word[y] not in word[x+1:y]
                       for x,y in BASE['returns'](full[a:b]))
        else:
            assert example['status']=='INFEASIBLE'
    assert accepted==whole['retained_core'] and {c for c,_ in accepted}=={' '}
    assert len(whole['full'])==1 and whole['full'][0]['status']=='UNKNOWN'
    log_status(whole['full'][0])
    assert 'Starting search' in (HERE/whole['full'][0]['log']).read_text()
    original=json.loads((ROOT/'experiments/three_slot_joint_partition/all_93.json').read_bytes())['panels']['E5']['word']
    for row in fragments['tested']:
        a,b=row['start'],row['stop']
        for v in ('injective','space','control'):
            if v not in row:
                continue
            item=row[v]
            log_status(item)
            if 'recipe' in item:
                word=IDs(source(a,b)) if v=='injective' else item['word']
                full_replay(item,full[a:b],word)
                if v=='space':
                    assert respects(source(a,b),word) and item['extra_meaning']==' '
                if v=='control':
                    seq=original[a:b]
                    x,y=list(dict.fromkeys(seq))[:2]
                    merged=[x if u==y else u for u in seq]
                    assert respects(merged,word)
    a,b=fragments['contradiction']
    assert (a,b)==(27,51)
    end=[o for o in fragments['tested'] if (o['start'],o['stop'])==(a,b)][0]
    assert end['injective']['status']==end['space']['status']=='INFEASIBLE'
    assert end['control']['status']=='OPTIMAL'
    candidates=[IDs(source(a,b))]+[w for c,_,w in splits(source(a,b)) if c==' ']
    verified=[]
    for word in candidates:
        verdict=solve(word,full[a:b],41,8,16)
        assert verdict['status']=='INFEASIBLE'
        verified.append(verdict['status'])
    return dict(core_one_alias=len(accepted),core_tested=len(opts),full_plant='UNKNOWN',
                fragment=[a,b],fixed_word_confirmations=len(verified))


def main():
    corpus=sha(CORPUS.read_bytes())
    scripts={'result':'run','repair':'repair','whole':'whole','core':'core','fragments':'fragments'}
    evidence={name:(HERE/(name+'.json')).read_bytes() for name in scripts}
    record={name:json.loads(data) for name,data in evidence.items()}
    for name,script in scripts.items():
        assert record[name]['corpus_sha256']==corpus
        assert record[name]['code_sha256']==sha((HERE/(script+'.py')).read_bytes())
    assert record['core']['inputs_sha256']==sha(evidence['result'])
    assert record['whole']['first_sha256']==sha(evidence['repair'])
    assert record['fragments']['whole_sha256']==sha(evidence['whole'])
    result=dict(status='PASS',code_sha256=sha(Path(__file__).read_bytes()),corpus_sha256=corpus,
                evidence={k:sha(v) for k,v in evidence.items()},source=audit_source(record['result'],record['core']),
                physical=audit_physical(record['repair'],record['whole'],record['fragments']))
    (HERE/'audit.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print('PASS',result['source'],result['physical'])


if __name__=='__main__':
    main()
