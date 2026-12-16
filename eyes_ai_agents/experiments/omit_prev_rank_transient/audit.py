import difflib
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
OLD=BASE/'omit_prev_r3'
WINDOWS=((0,28,1,33,28),(0,32,0,62,33))


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def replay(rows,key,rule):
    assert sorted(key)==list(range(83))
    records=[]
    for row in rows:
        deck=list(key)
        last=None
        word,slots=[],[]
        for card in row:
            allowed=[j for j,c in enumerate(deck) if c!=last]
            index=deck.index(card)
            if index not in allowed:
                break
            p=allowed.index(index)
            if p>=rule['K']:
                break
            word.append(p)
            slots.append(index)
            if p==0:
                deck=[deck[j] for j in rule['trigger']]
            else:
                s=rule['stride']
                deck=deck[s:]+deck[:s]
            last=card
        records.append(dict(word=word,slots=slots))
    return records


def aligned(records,skip):
    differences=[]
    for a,p,b,q,n in WINDOWS:
        wa,wb=records[a]['word'][p:p+n],records[b]['word'][q:q+n]
        assert len(wa)==n and wa==wb
        sa,sb=records[a]['slots'][p:p+n],records[b]['slots'][q:q+n]
        changed=[i for i,(x,y) in enumerate(zip(sa,sb)) if x!=y]
        assert changed==list(range(len(changed)))
        assert len(changed)<=skip
        differences.append(changed)
    return differences


def inspect(batch,label,rows):
    raw=(HERE/(label+'.txt')).read_bytes()
    assert sha(raw)==batch['output_sha256']
    lines=raw.decode().splitlines()
    checks=[]
    for i,(line,record) in enumerate(zip(lines,batch['records'],strict=True)):
        native=record['native']
        fields=line.split()
        assert int(fields[0])==i and int(fields[1])==native['status']
        assert int(fields[2])==native['fork_surv'] and int(fields[3])==native['nodes']
        assert float(fields[6])==native['seconds']
        if native['status']!=1:
            assert len(fields)==7
            continue
        assert len(fields)==177
        root=list(map(int,fields[11:94]))
        assert root==native['init_deck']
        assert sha(bytes(root))==record['root_sha256']
        got=replay(rows,root,record['rule'])
        assert list(map(lambda r:len(r['word']),got))==record['body_lengths']
        assert aligned(got,record['skip'])==record['slot_differences']
        checks.append(dict(label=record['rule']['label'],root_sha256=record['root_sha256'],
                           lengths=record['body_lengths'],slot_differences=record['slot_differences']))
    return checks


def independent_bound(rule,rows):
    def visit(deck,prev,labels,depth):
        if depth==len(rows[0]):
            return depth
        omitted=[deck.index(label) for label in prev]
        best=depth
        for rank in range(rule['K']):
            indices=[rank+(rank>=q) for q in omitted]
            if indices[0]==indices[1]:
                continue
            tokens=[deck[j] for j in indices]
            bindings=[]
            for row,known,token in zip(rows,labels,tokens):
                label=row[depth]
                if label in known and known[label]!=token:
                    break
                if label not in known and token in known.values():
                    break
                bindings.append(known | {label:token})
            if len(bindings)!=2:
                continue
            s=rule['stride']
            after=[deck[i] for i in rule['trigger']] if rank==0 else deck[s:]+deck[:s]
            best=max(best,visit(after,tokens,bindings,depth+1))
        return best

    return max(visit(list(range(83)),[a,b],[{},{}],0) for a,b in ((0,82),(82,0)))


def main():
    raw=(HERE/'result.json').read_bytes()
    result=json.loads(raw)
    corpus=(HERE.parents[1]/'data/corpus.json').read_bytes()
    full=json.loads(corpus)['full']
    assert sum(map(len,full.values()))==1036
    assert result['corpus_sha256']==sha(corpus)
    assert result['source_sha256']==sha((HERE/'run.py').read_bytes())
    old=(OLD/'c1omit.cpp').read_bytes()
    new=(HERE/'c1rank.cpp').read_bytes()
    assert result['old_code_sha256']==sha(old) and result['code_sha256']==sha(new)
    assert result['entry_audit_sha256']==sha((BASE/'omit_prev_entry_memory'/'result.json').read_bytes())
    assert result['historical_sha256']==sha((OLD/'part2_result.json').read_bytes())
    diff=list(difflib.unified_diff(old.decode().splitlines(),new.decode().splitlines(),n=0))
    assert 'static bool literalVerify' not in '\n'.join(diff)
    assert not any('solveRule(' in x and 'C.load' not in x for x in diff if x[:1] in ('+','-'))
    controls=[]
    for i,p in enumerate(result['controls']):
        assert sha(bytes(p['root']))==p['root_sha256']
        got=replay(p['rows'],p['root'],p)
        assert [r['word'] for r in got]==p['ranks']
        assert aligned(got,1)==p['true_different_slots'] and any(p['true_different_slots'])
        evaluations={}
        for field,skip in (('relaxed',1),('clean',0)):
            b=p[field]
            evaluations[field]=inspect(b,f'plant{i}_skip{skip}',p['rows'])
        controls.append(dict(seed=p['seed'],known_slots=p['true_different_slots'],replays=evaluations))
    eyes=result['eyes']
    checked=[]
    statuses={}
    if eyes:
        checked=inspect(eyes,'eyes_skip1',[full[n][1:] for n in ('W1','E2')])
        for rec in eyes['records']:
            status=rec['native']['status']
            statuses[status]=statuses.get(status,0)+1
            if status==1:
                root=rec['native']['init_deck']
                lengths={}
                for name,row in full.items():
                    lengths[name]=len(replay([row[1:]],root,rec['rule'])[0]['word'])
                assert lengths==rec['all_nine_lengths']
    bound_bytes=(HERE/'bound.json').read_bytes()
    bound=json.loads(bound_bytes)
    assert bound['input_sha256']==sha(raw)
    assert bound['source_sha256']==sha((HERE/'bound.py').read_bytes())
    assert bound['corpus_sha256']==sha(corpus)
    exact_bounds={}
    examples={'H5':[full['W1'][29:57],full['E2'][34:62]],
              'W1S':[full['W1'][33:66],full['W1'][63:96]]}
    for item in eyes['records']:
        rule=item['rule']
        label=rule['label']
        exact_bounds[label]={}
        for name,pair in examples.items():
            info=bound['trials'][label][name]
            assert info['exhausted']
            best=independent_bound(rule,pair)
            assert best==info['max_observed']
            exact_bounds[label][name]=best
    later={}
    target=[full[n][1:] for n in ('W1','E2')]
    if (HERE/'tail.json').exists():
        tail_bytes=(HERE/'tail.json').read_bytes()
        tail=json.loads(tail_bytes)
        assert tail['history_sha256']==sha(raw) and tail['code_sha256']==sha(new)
        assert tail['runner_sha256']==sha((HERE/'resolve_tail.py').read_bytes())
        assert tail['corpus_sha256']==sha(corpus)
        later['tail']=dict(hash=sha(tail_bytes),replays=inspect(tail,'tail_skip1',target),
                           statuses=[rec['native']['status'] for rec in tail['records']])
    if (HERE/'two.json').exists():
        two_bytes=(HERE/'two.json').read_bytes()
        two=json.loads(two_bytes)
        assert two['parent_sha256']==sha(raw) and two['solver_sha256']==sha(new)
        assert two['source_sha256']==sha((HERE/'two.py').read_bytes())
        assert two['bound_sha256']==sha(bound_bytes) and two['corpus_sha256']==sha(corpus)
        p=two['plant']
        assert sha(bytes(p['root']))==p['root_sha256']
        physical=replay(p['rows'],p['root'],p['rule'])
        assert [r['word'] for r in physical]==p['words']
        assert aligned(physical,2)==p['differences'] and [0,1] in p['differences']
        later['two']=dict(hash=sha(two_bytes),plant_differences=p['differences'],checks={})
        for key,label,rows in (('control2','two_plant_skip2',p['rows']),
                               ('control1','two_plant_skip1',p['rows']),
                               ('eyes','two_eyes_skip2',target)):
            if key not in two:
                continue
            result_check=inspect(two[key],label,rows)
            later['two']['checks'][key]=dict(replays=result_check,
                                             statuses=[r['native']['status'] for r in two[key]['records']])
            if key=='eyes':
                assert all(max(exact_bounds[r['rule']['label']].values())<=2 for r in two[key]['records'])
    output=dict(corpus_sha256=sha(corpus),result_sha256=sha(raw),controls=controls,
                exact_startup_bounds=exact_bounds,later=later,
                eyes_statuses=statuses,eyes_replays=checked,source_diff_sha256=sha('\n'.join(diff).encode()))
    (HERE/'audit.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(output))


if __name__=='__main__':
    main()
