import collections
import hashlib
import importlib.util
import json
import random
import time
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
CHART=ROOT/'experiments/pivot_affine_chart/run.py'
ENSEMBLE=ROOT/'experiments/pivot_key_ensemble/run.py'


def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    out=importlib.util.module_from_spec(spec);spec.loader.exec_module(out);return out


M=module(CHART,'packed_affine_chart');E=module(ENSEMBLE,'projected_initial_keys');S=M.S


def run_dataset(rows,name):
    started=time.monotonic();records=[]
    for a in range(1,83):
        for b in range(83):
            ev=M.pair_rows(rows,a,b,0);status,certificate=M.screen(ev)
            records.append(dict(a=a,b=b,status=status,certificate=certificate))
    print(name,'prechecks',dict(collections.Counter(r['status'] for r in records)),flush=True)
    native=0
    for r in records:
        if r['status']!='PENDING':
            continue
        remaining=600-(time.monotonic()-started)
        if remaining<=0:
            break
        ev=M.pair_rows(rows,r['a'],r['b'],0)
        train=[[pair for raw,pair in ev[p]] for p in S.TRAIN]
        r['binding_sha256']=S.digest(train)
        prefix=M.C.solve([rr[:40] for rr in train],13,seconds=min(5,remaining))
        r['native_prefix']=prefix;native+=1
        if prefix['status']=='INFEASIBLE':
            r['status']='PREFIX_INFEASIBLE'
        else:
            remaining=600-(time.monotonic()-started)
            if remaining<=0:
                r['status']='UNKNOWN_BUDGET';break
            keys=E.enumerate_keys(train,13,seconds=min(60,remaining),key_cap=128)
            r['key_enumeration']=keys
            if keys['complete'] and not keys['decks']:
                r['status']='FULL_INFEASIBLE'
            elif keys['decks']:
                r['status']='TRAIN_KEYS'
            else:
                r['status']='UNKNOWN_ENUM'
        if native%100==0:
            print(name,'native',native,'elapsed',round(time.monotonic()-started,1),dict(collections.Counter(x['status'] for x in records)),flush=True)
    for r in records:
        if r['status']=='PENDING':
            r['status']='UNPROCESSED_BUDGET'
    frozen=[dict(a=r['a'],b=r['b'],decks=r['key_enumeration']['decks']) for r in records if r['status']=='TRAIN_KEYS']
    freeze_hash=S.digest(frozen)
    survivors=[]
    for r in records:
        if r['status']!='TRAIN_KEYS':
            continue
        labels=[((v-r['b'])*pow(r['a'],-1,83))%83 for v in range(83)]
        decodes=[]
        for deck in r['key_enumeration']['decks']:
            train=S.decode([rows[p] for p in S.TRAIN],labels,deck);assert train is not None
            reserve=S.decode([rows[p] for p in S.RESERVE],labels,deck)
            decodes.append(dict(deck=deck,train=train,reserve=reserve,
                                key_sha256=S.digest(dict(labels=labels,deck=deck))))
            if reserve is not None:
                survivors.append(dict(a=r['a'],b=r['b'],deck=deck,
                                      full_decoded=S.decode(rows,labels,deck)))
        r['frozen_key_decodes']=decodes
        valid=any(d['reserve'] is not None for d in decodes)
        if valid:
            r['status']='WITNESS_COMPLETE' if r['key_enumeration']['complete'] else 'WITNESS_INCOMPLETE'
        else:
            r['status']='RESERVE_REJECTED' if r['key_enumeration']['complete'] else 'UNKNOWN_ENUM'
    assert S.digest(frozen)==freeze_hash
    counts=dict(collections.Counter(r['status'] for r in records))
    complete=not any(k.startswith(('UNKNOWN','UNPROCESSED')) or k=='WITNESS_INCOMPLETE' for k in counts)
    out=dict(name=name,rows_sha256=S.digest(rows),records=records,freeze_sha256=freeze_hash,
             survivors=survivors,complete=complete,status_counts=counts,native_configs=native,
             elapsed_seconds=time.monotonic()-started)
    (HERE/f'{name}.json').write_text(json.dumps(out,separators=(',',':'))+'\n',encoding='utf-8')
    print(name,'DONE',round(out['elapsed_seconds'],2),counts,'keys',len(survivors),flush=True)
    return out


def source(lengths):
    rng=random.Random(649000);a=rng.randrange(1,83);b=rng.randrange(83)
    labels=[((v-b)*pow(a,-1,83))%83 for v in range(83)];deck=rng.sample(range(13),13)
    inputs=[[rng.randrange(71) for _ in range(n)] for n in lengths];rows=[]
    for ops in inputs:
        cards=deck[:];row=[]
        for code in ops:
            if code>=66:
                row.append(labels[78+code-66])
            else:
                i,j=S.HEADS[code];row.append(labels[S.PAIRS.index(tuple(sorted((cards[i],cards[j]))))])
                cards[0],cards[i],cards[j]=cards[i],cards[j],cards[0]
        rows.append(row)
    return dict(seed=649000,a=a,b=b,labels=labels,deck=deck,inputs=inputs,rows=rows,
                source_sha256=S.digest(rows),input_sha256=S.digest(inputs),
                key_sha256=S.digest(dict(a=a,b=b,labels=labels,deck=deck)))


def main():
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];rows=[full[n] for n in S.NAMES]
    assert sum(map(len,rows))==1036
    src=source(list(map(len,rows)));(HERE/'source.json').write_text(json.dumps(src,indent=2)+'\n',encoding='utf-8')
    control=run_dataset(src['rows'],'control')
    truth=any((k['a'],k['b'],k['deck'])==(src['a'],src['b'],src['deck']) for k in control['survivors'])
    gate=control['complete'] and truth and all(k['full_decoded']==src['inputs'] for k in control['survivors'])
    actual=run_dataset(rows,'target') if gate else None
    files=[ROOT/'data/corpus.json',CHART,ENSEMBLE,M.ENGINE,E.ENGINE,E.C.GENERATOR,HERE/'PLAN.md',Path(__file__),HERE/'source.json',HERE/'control.json']
    if actual is not None:
        files.append(HERE/'target.json')
    hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
    out=dict(hashes=hashes,gate_pass=bool(gate),actual_admitted=actual is not None,
             control_counts=control['status_counts'],target_counts=actual['status_counts'] if actual else None)
    (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
