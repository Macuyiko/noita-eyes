import json
import random
import subprocess
import sys
import tempfile
from pathlib import Path

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
OLDER=BASE/'omit_prev_r3'
sys.path.insert(0,str(BASE/'cluster1_r3_screen'))
from calibrate import (
    CORPUS_JSON, IMAGE, OPS_BIN, OPS_JSON, build_n1048_G, compose,
    format_corpus, parse_results, rot, sha,
)


WINDOWS=((0,28,1,33,28),(0,32,0,62,33))
WIDTH=37


def encode(root,word,stride,trigger):
    deck=root.copy()
    previous=None
    cipher=[]
    slots=[]
    for p in word:
        omit=83 if previous is None else deck.index(previous)
        slot=p+(p>=omit)
        previous=deck[slot]
        cipher.append(previous)
        slots.append(slot)
        deck=[deck[i] for i in (trigger if p==0 else rot(stride))]
    return cipher,slots


def decode(root,cipher,stride,trigger):
    ordinary=[(j-stride)%83 for j in range(83)]
    inverse_trigger=[trigger.index(j) for j in range(83)]
    positions=[root.index(j) for j in range(83)]
    word,reads=[],[]
    prev=None
    for card in cipher:
        slot=positions[card]
        omit=83 if prev is None else positions[prev]
        if slot==omit:
            break
        rank=slot-(slot>omit)
        if rank>=WIDTH:
            break
        reads.append(slot)
        word.append(rank)
        step=inverse_trigger if rank==0 else ordinary
        positions=[step[j] for j in positions]
        prev=card
    return word,reads


def differing_slots(reads):
    return [[i for i in range(n) if reads[a][p+i]!=reads[b][q+i]] for a,p,b,q,n in WINDOWS]


def isomorphic(data):
    return all(len(set(data[a][p:p+n]))==len(set(data[b][q:q+n]))==
               len(set(zip(data[a][p:p+n],data[b][q:q+n]))) for a,p,b,q,n in WINDOWS)


def plant(name,stride,seed0):
    trigger=build_n1048_G(name,stride)
    for seed in range(seed0,seed0+8192):
        rng=random.Random(seed)
        root=rng.sample(range(83),83)

        def draw(n):
            return [0 if rng.random()<0.16 else rng.randrange(1,WIDTH) for _ in range(n)]

        opening,west,east,h5,gap=(draw(n) for n in (24,4,9,28,6))
        if west[0]==east[0]:
            continue
        subseq=h5[4:]+gap
        words=[opening+west+h5+gap+subseq+subseq[:3]+draw(7),
               opening+east+h5+draw(56)]
        results=[encode(root,w,stride,trigger) for w in words]
        rows,slots=map(list,zip(*results))
        bursts=differing_slots(slots)
        if not (any(bursts) and all(case in ([],[0]) for case in bursts) and isomorphic(rows)):
            continue
        assert [decode(root,row,stride,trigger)[0] for row in rows]==words
        return dict(seed=seed,seed_start=seed0,label=name,K=WIDTH,stride=stride,trigger=trigger,
                    root=root,root_sha256=sha(bytes(root)),rows=rows,ranks=words,
                    true_different_slots=bursts)
    raise RuntimeError(f'No matching control for {name} in seed budget')


def targets():
    blob=OPS_BIN.read_bytes()
    meta=json.loads(OPS_JSON.read_text())
    names={name:list(blob[i*83:(i+1)*83]) for i,name in enumerate(meta['names'][:meta['ncore']])}
    output=[]
    for stride in (1,37):
        a=rot(stride)
        deck_piles=[i for offset in range(3) for i in range(offset,83,3)]
        updates=[(name,build_n1048_G(name,stride)) for name in ('REV_TAIL','FARO82','MONGEAN','INV83')]
        updates.extend([
            ('faro41t_post',compose(a,names['faro 41 top'])),
            ('milk_a_post',compose(a,names['milk a'])),
            ('rev_K_post',compose(a,list(range(WIDTH-1,-1,-1))+list(range(WIDTH,83)))),
            ('piles3_post',compose(a,deck_piles)),
        ])
        seen=set()
        for name,b in updates:
            if compose(a,b)!=compose(b,a) and tuple(b) not in seen:
                output.append(dict(label=f'{name}|s{stride}|K{WIDTH}',K=WIDTH,stride=stride,trigger=b))
                seen.add(tuple(b))
    return output


def main():
    raw=CORPUS_JSON.read_bytes()
    full=json.loads(raw)['full']
    assert sum(map(len,full.values()))==1036
    audit=(BASE/'omit_prev_entry_memory'/'result.json').read_bytes()
    historical=(OLDER/'part2_result.json').read_bytes()
    assert sha(raw)==json.loads(audit)['corpus_sha256']
    assert json.loads(historical)['hashes']['corpus.json']==sha(raw)
    controls=[plant('FARO82',1,1215001),plant('REV_TAIL',31,1216001)]
    result=dict(corpus_sha256=sha(raw),source_sha256=sha(Path(__file__).read_bytes()),
                code_sha256=sha((HERE/'c1rank.cpp').read_bytes()),
                old_code_sha256=sha((OLDER/'c1omit.cpp').read_bytes()),
                entry_audit_sha256=sha(audit),historical_sha256=sha(historical),image=IMAGE,
                controls=controls,eyes=[])

    def save():
        dest=HERE/'result.json'
        temp=dest.with_suffix('.tmp')
        temp.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
        temp.replace(dest)

    save()
    with tempfile.TemporaryDirectory(prefix='eyes-rank-') as folder:
        place=Path(folder)
        (place/'c1rank.cpp').write_bytes((HERE/'c1rank.cpp').read_bytes())

        def docker(command,timeout):
            return subprocess.run(['docker','run','--rm','--cpus=12','--mount',
                                   f'type=bind,source={place},target=/w','-w','/w',
                                   '--entrypoint',command[0],IMAGE,*map(str,command[1:])],
                                  capture_output=True,text=True,timeout=timeout,check=True).stdout.strip()

        docker(['g++','-std=c++17','-O3','-fopenmp','-Wall','c1rank.cpp','-o','c1rank'],50)

        def solve(rows,rules,skip,label):
            formatted=format_corpus(*rows)
            native_rules=''.join(f"{i} {r['K']} {r['stride']} "+' '.join(map(str,r['trigger']))+'\n'
                                 for i,r in enumerate(rules))
            (place/'corpus').write_bytes(formatted.encode())
            (place/'rules').write_bytes(native_rules.encode())
            summary=docker(['/w/c1rank','corpus','rules','output',1,1,200_000_000,45,
                            min(12,len(rules)),skip,skip],150)
            output=(place/'output').read_bytes()
            (HERE/(label+'.txt')).write_bytes(output)
            responses=parse_results(output.decode())
            assert len(responses)==len(rules)
            records=[]
            for rule,response in zip(rules,responses):
                record=dict(rule=rule,skip=skip,native=response)
                if response['status']==1:
                    key=response['init_deck']
                    p=[decode(key,row,rule['stride'],rule['trigger']) for row in rows]
                    ranks,slots=map(list,zip(*p))
                    assert all(len(ranks[a])>=lo+n and len(ranks[b])>=hi+n and
                               ranks[a][lo:lo+n]==ranks[b][hi:hi+n] for a,lo,b,hi,n in WINDOWS)
                    differences=differing_slots(slots)
                    assert all(all(i<skip for i in q) for q in differences)
                    record.update(root_sha256=sha(bytes(key)),body_lengths=list(map(len,ranks)),
                                  slot_differences=differences)
                records.append(record)
            return dict(summary=summary,records=records,output_sha256=sha(output),
                        corpus_input_sha256=sha(formatted.encode()),rules_sha256=sha(native_rules.encode()))

        for i,control in enumerate(controls):
            rule={k:control[k] for k in ('label','K','stride','trigger')}
            control['relaxed']=solve(control['rows'],[rule],1,f'plant{i}_skip1')
            control['clean']=solve(control['rows'],[rule],0,f'plant{i}_skip0')
            save()
            print(i,control['seed'],control['true_different_slots'],
                  control['relaxed']['summary'],control['clean']['summary'],flush=True)
        if any(c['relaxed']['records'][0]['native']['status']!=1 for c in controls):
            return
        rules=targets()
        eyes=[full[name][1:] for name in ('W1','E2')]
        result['eyes']=solve(eyes,rules,1,'eyes_skip1')
        for record in result['eyes']['records']:
            if record['native']['status']==1:
                root=record['native']['init_deck']
                rule=record['rule']
                record['all_nine_lengths']={name:len(decode(root,seq[1:],rule['stride'],rule['trigger'])[0])
                                            for name,seq in full.items()}
        save()
        print(result['eyes']['summary'],flush=True)


if __name__=='__main__':
    main()
