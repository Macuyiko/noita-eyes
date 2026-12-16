import json
import random
import sys
from collections import Counter
from pathlib import Path

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
RANK=BASE/'omit_prev_rank_transient'
CUTS=BASE/'omit_prev_repeat_cuts'
sys.path.insert(0,str(RANK))
from audit import replay
from run import CORPUS_JSON, OPS_BIN, OPS_JSON, WINDOWS, format_corpus, sha


def slot_differences(decoded,limits):
    records=[]
    for (a,p,b,q,n),limit in zip(WINDOWS,limits,strict=True):
        x,y=decoded[a]['word'][p:p+n],decoded[b]['word'][q:q+n]
        assert len(x)==n and x==y
        u,v=decoded[a]['slots'][p:p+n],decoded[b]['slots'][q:q+n]
        mismatch=[i for i,(s,t) in enumerate(zip(u,v)) if s!=t]
        assert mismatch==list(range(len(mismatch))) and len(mismatch)<=limit
        records.append(mismatch)
    return records


def check_batch(batch,rows,full=None):
    raw=(HERE/(batch['label']+'.txt')).read_bytes()
    assert sha(raw)==batch['output_sha256']
    assert sha(format_corpus(*rows).encode())==batch['input_sha256']
    lines=[]
    status={}
    for i,(line,entry) in enumerate(zip(raw.decode().splitlines(),batch['records'],strict=True)):
        fields=line.split()
        rule=entry['rule']
        native=entry['native']
        lines.append(f"{i} {rule['K']} {rule['stride']} "+' '.join(map(str,rule['trigger']))+'\n')
        assert int(fields[0])==i
        assert int(fields[1])==native['status'] and float(fields[6])==native['seconds']
        assert int(fields[2])==native['fork_surv'] and int(fields[3])==native['nodes']
        name=rule['label']
        assert name not in status
        status[name]=native['status']
        if status[name]!=1:
            assert len(fields)==7
            continue
        root=list(map(int,fields[11:94]))
        assert root==native['init_deck'] and sorted(root)==list(range(83))
        assert sha(bytes(root))==entry['root_sha256']
        trace=replay(rows,root,rule)
        assert [len(a['word']) for a in trace]==entry['body_lengths']
        assert slot_differences(trace,entry['allowances'])==entry['slot_differences']
        if full is not None:
            assert {panel:len(replay([seq[1:]],root,rule)[0]['word'])
                    for panel,seq in full.items()}==entry['all_nine_lengths']
    assert sha(''.join(lines).encode())==batch['rule_sha256']
    return status


def transition_oracle():
    rng=random.Random(1217009)
    tested=0
    for n,width in ((5,3),(5,4),(83,37),(83,63),(83,82)):
        for slot in range(n):
            for prior in range(n):
                rank=slot-int(slot>prior)
                if slot==prior or rank>=width:
                    continue
                for _ in range(2):
                    curr={slot,*rng.sample(range(n),rng.randrange(n))}
                    prev={prior,*rng.sample(range(n),rng.randrange(n))}
                    first=set(range(width))
                    if rank==0:
                        allowed={0,1} if 0 in prev else {0}
                    else:
                        allowed=set(range(1,width+int(bool(prev & first))))
                    curr&=allowed
                    if rank==0 and 0 not in curr:
                        prev&={0}
                    if rank and not (curr & first):
                        prev&=first
                    assert slot in curr and prior in prev
                    tested+=1
    return tested


def check_run(filename,runner,solver,localname):
    source=CORPUS_JSON.read_bytes()
    full=json.loads(source)['full']
    raw=(HERE/filename).read_bytes()
    result=json.loads(raw)
    assert result['corpus_sha256']==sha(source)
    assert sum(map(len,full.values()))==1036
    for field,path in (
        ('runner_sha256',HERE/runner),('local_sha256',CUTS/'local.cpp'),
        ('solver_sha256',solver),('prior_sha256',CUTS/'result.json'),
        ('prior_local_sha256',CUTS/'confirm.json'),('ops_sha256',OPS_BIN),
        ('ops_meta_sha256',OPS_JSON),
    ):
        assert sha(path.read_bytes())==result[field]
    local=(HERE/localname).read_bytes()
    assert sha(local)==result['local_output_sha256']
    local_rows=[str(len(result['local']))]
    recipes={}
    allow={}
    certainty=Counter()
    for i,(line,entry) in enumerate(zip(local.decode().splitlines(),result['local'],strict=True)):
        fields=list(map(int,line.split()))
        assert fields[:5]==[i,entry['status'],entry['depth'],entry['nodes'],entry['orientation']]
        rule=entry['rule']
        a,b=entry['rows']
        local_rows.append(' '.join(map(str,(len(a),rule['K'],rule['stride'],*rule['trigger'],*a,*b))))
        if i==0:
            assert entry['window']=='control' and entry['status']==1 and entry['depth']==19
            deck=list(range(83))
            prior=[0,82] if entry['orientation'] else [82,0]
            emits=[[],[]]
            for rank in fields[5:]:
                q=[deck.index(c) for c in prior]
                reads=[rank+int(rank>=j) for j in q]
                assert reads[0]!=reads[1]
                prior=[deck[j] for j in reads]
                for row,label in zip(emits,prior):
                    row.append(label)
                s=rule['stride']
                deck=[deck[j] for j in rule['trigger']] if rank==0 else deck[s:]+deck[:s]
            for x,y in zip(emits,(a,b)):
                assert len(x)==len(y)==19 and len(set(x))==len(set(y))==len(set(zip(x,y)))
            continue
        name=rule['label']
        recipes[name]=rule
        w=entry['window']
        windows={'H5':(full['W1'][29:57],full['E2'][34:62],23),
                 'W1S':(full['W1'][33:66],full['W1'][63:96],19)}
        x,y,length=windows[w]
        assert [a,b]==[x[:length],y[:length]]
        st=entry['status']
        if st==0:
            assert entry['depth']<length
        certainty[st]+=1
        allow.setdefault(name,[]).append(1 if st==0 else len(x))
    assert sha(('\n'.join(local_rows)+'\n').encode())==result['local_input_sha256']
    assert len(recipes)==30
    assert Counter(r['K'] for r in recipes.values())=={82:15,63:15}
    plants={}
    for p in result['plants']:
        rule=p['rule']
        deck=p['root']
        assert sha(bytes(deck))==p['root_sha256']
        physical=replay(p['rows'],deck,rule)
        assert [s['word'] for s in physical]==p['words']
        assert slot_differences(physical,[1,1])==p['known_slot_differences']
        assert max(max(w[:61]) for w in p['words'])>=rule['K']-2
        left_runs=p['words'][0][32:62]
        assert len(left_runs)==30
        assert [r==0 for r in left_runs+left_runs[:3]]==[r==0 for r in p['words'][0][62:95]]
        plants[rule['K']]=list(check_batch(p['run'],p['rows']).values())[0]
    verdicts={}
    for batch in result['batches']:
        rows=[full[k][1:] for k in ('W1','E2')]
        got=check_batch(batch,rows,full)
        for r in batch['records']:
            label=r['rule']['label']
            assert recipes[label]==r['rule'] and allow[label]==r['allowances']
        assert not verdicts.keys() & got.keys()
        verdicts.update(got)
    inherited=set()
    for rec in result['inferred']:
        l,h=rec['narrow'],rec['wide']
        assert l not in verdicts and h in verdicts and verdicts[h]==0
        a,b=recipes[l],recipes[h]
        assert a['K']==63 and b['K']==82
        assert (a['stride'],a['trigger'])==(b['stride'],b['trigger'])
        assert l not in inherited
        inherited.add(l)
    unseen=set(result['unrun'])
    assert not unseen & (set(verdicts)|inherited)
    assert unseen | set(verdicts) | inherited==set(recipes)
    counts={}
    for width in (82,63):
        tally=Counter(st for name,st in verdicts.items() if recipes[name]['K']==width)
        counts[width]=dict(no=tally[0],sat=tally[1],cap=tally[2],
                           inferred=sum(recipes[n]['K']==width for n in inherited),
                           unrun=sum(recipes[n]['K']==width for n in unseen))
    audit=dict(result_sha256=sha(raw),corpus_sha256=sha(source),local=dict(certainty),
               controls=plants,native=counts,completed={k:v for k,v in verdicts.items() if v!=2},
               capped=[k for k,v in verdicts.items() if v==2])
    if 'initial_sha256' in result:
        assert sha((HERE/'result.json').read_bytes())==result['initial_sha256']
        original=json.loads((HERE/'result.json').read_bytes())
        assert result['local_input_sha256']==original['local_input_sha256']
        reference=(RANK/'result.json').read_bytes()
        assert sha(reference)==result['small_control_sha256']
        control=json.loads(reference)['controls'][0]
        audit['small_control']=list(check_batch(result['small_control'],control['rows']).values())[0]
        for a,b in zip(result['plants'],original['plants']):
            assert {k:v for k,v in a.items() if k!='run'}=={k:v for k,v in b.items() if k!='run'}
    return audit


def main():
    base=check_run('result.json','run_initial.py',RANK/'c1rank.cpp','local.txt')
    refined=check_run('refined.json','run_schedule.py',HERE/'c1schedule.cpp','refined_local.txt')
    forks=check_run('forks.json','run_wide.py',HERE/'c1fork.cpp','forks_local.txt')
    audit=dict(initial=base,refined=refined,forks=forks,read_guard_fixtures=transition_oracle())
    if (HERE/'capped37.json').exists():
        receipt=(HERE/'capped37.json').read_bytes()
        old_proof=(CUTS/'audit.json').read_bytes()
        done=json.loads(receipt)
        assert done['corpus_sha256']==base['corpus_sha256']
        assert done['prior_sha256']==sha(old_proof)
        assert done['catalogue_sha256']==sha((CUTS/'result.json').read_bytes())
        assert done['refined_sha256']==refined['result_sha256']
        assert done['source_sha256']==sha((HERE/'capped.py').read_bytes())
        assert done['solver_sha256']==sha((HERE/'c1schedule.cpp').read_bytes())
        full=json.loads(CORPUS_JSON.read_bytes())['full']
        rows=[full[k][1:] for k in ('W1','E2')]
        verdicts=check_batch(done,rows)
        assert set(verdicts)==set(json.loads(old_proof)['capped'])
        all_nine={}
        for record in done['records']:
            rule=record['rule']
            if record['native']['status']==1:
                key=record['native']['init_deck']
                all_nine[rule['label']]={name:len(replay([row[1:]],key,rule)[0]['word'])
                                         for name,row in full.items()}
        audit['capped37']=dict(receipt_sha256=sha(receipt),verdicts=verdicts,all_nine=all_nine)
    (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(audit),flush=True)


if __name__=='__main__':
    main()
