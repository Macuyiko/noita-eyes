import collections
import hashlib
import importlib.util
import json
import random
import time
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
ENGINE=ROOT/'experiments/pivot_order_cp/run.py'
spec=importlib.util.spec_from_file_location('calibrated_position_cp',ENGINE)
C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
S=C.S


def pair_rows(rows,a,b,h):
    return [[(i,S.PAIRS[v]) for i,c in enumerate(row) if i>=h and (v:=(a*c+b)%83)<78] for row in rows]


def screen(events):
    for p in S.TRAIN:
        for (i,x),(j,y) in zip(events[p],events[p][1:]):
            if x==y:
                return 'PAIR_REPEAT',dict(panel=p,first=i,last=j,pair=x)
    firsts=[dict(panel=p,raw=events[p][0][0],pair=events[p][0][1]) for p in S.TRAIN if events[p]]
    if len({x for r in firsts for x in r['pair']})==13:
        return 'RESET_PIVOT_COVER',dict(firsts=firsts)
    forks={}
    for p in S.TRAIN:
        prefix=[]
        for k,(raw,pair) in enumerate(events[p]):
            if k:
                key=tuple(prefix)
                forks.setdefault(key,[]).append(dict(panel=p,raw=raw,pair=pair))
            prefix.append(pair)
    for prefix,branches in forks.items():
        a,b=prefix[-1]
        left=next((r for r in branches if a in r['pair']),None)
        right=next((r for r in branches if b in r['pair']),None)
        if left is not None and right is not None:
            return 'FORK_PIVOT_COVER',dict(prefix=prefix,branches=[left,right])
    return 'PENDING',None


def run_dataset(rows,name):
    started=time.monotonic();records=[]
    for h in (0,1,2):
        for a in range(1,83):
            for b in range(83):
                events=pair_rows(rows,a,b,h);status,certificate=screen(events)
                records.append(dict(h=h,a=a,b=b,status=status,certificate=certificate))
    print(name,'prechecks',dict(collections.Counter(r['status'] for r in records)),round(time.monotonic()-started,2),flush=True)
    native=0
    for rec in records:
        if rec['status']!='PENDING':
            continue
        remaining=600-(time.monotonic()-started)
        if remaining<=0:
            break
        events=pair_rows(rows,rec['a'],rec['b'],rec['h'])
        train=[[pair for raw,pair in events[p]] for p in S.TRAIN]
        rec['binding_sha256']=S.digest(train)
        prefix=C.solve([row[:40] for row in train],13,seconds=min(5,remaining))
        rec['native_prefix']=prefix;native+=1
        if prefix['status']=='INFEASIBLE':
            rec['status']='PREFIX_INFEASIBLE'
        else:
            remaining=600-(time.monotonic()-started)
            if remaining<=0:
                rec['status']='UNKNOWN_BUDGET';break
            result=C.solve(train,13,seconds=min(60,remaining));rec['native_full']=result
            if 'deck' in result:
                rec['status']='WITNESS';rec['deck']=result['deck']
            elif result['status']=='INFEASIBLE':
                rec['status']='FULL_INFEASIBLE'
            else:
                rec['status']='UNKNOWN_NATIVE'
        if native%100==0:
            print(name,'native',native,'elapsed',round(time.monotonic()-started,1),'statuses',dict(collections.Counter(r['status'] for r in records)),flush=True)
    for r in records:
        if r['status']=='PENDING':
            r['status']='UNPROCESSED_BUDGET'
    witnesses=[r for r in records if r['status']=='WITNESS']
    frozen=[dict(h=r['h'],a=r['a'],b=r['b'],deck=r['deck']) for r in witnesses]
    freeze_hash=S.digest(frozen)
    for r in witnesses:
        labels=[((v-r['b'])*pow(r['a'],-1,83))%83 for v in range(83)]
        train=S.decode([rows[p][r['h']:] for p in S.TRAIN],labels,r['deck'])
        assert train is not None
        r['reserve_decoded']=S.decode([rows[p][r['h']:] for p in S.RESERVE],labels,r['deck'])
        r['key_sha256']=S.digest(dict(labels=labels,deck=r['deck']))
    out=dict(name=name,rows_sha256=S.digest(rows),records=records,freeze_sha256=freeze_hash,
             selected_key=frozen[0] if frozen else None,elapsed_seconds=time.monotonic()-started,
             status_counts=dict(collections.Counter(r['status'] for r in records)),native_configs=native,
             complete=not any(r['status'].startswith(('UNKNOWN','UNPROCESSED')) for r in records))
    (HERE/f'{name}.json').write_text(json.dumps(out,separators=(',',':'))+'\n',encoding='utf-8')
    print(name,'DONE',round(out['elapsed_seconds'],2),out['status_counts'],flush=True)
    return out


def source(lengths):
    rng=random.Random(647000);a=rng.randrange(1,83);b=rng.randrange(83)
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
    return dict(seed=647000,a=a,b=b,labels=labels,deck=deck,rows=rows,inputs=inputs,
                source_sha256=S.digest(rows),input_sha256=S.digest(inputs),
                key_sha256=S.digest(dict(a=a,b=b,labels=labels,deck=deck)))


def main():
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];rows=[full[p] for p in S.NAMES]
    assert sum(map(len,rows))==1036
    src=source(list(map(len,rows)))
    (HERE/'source.json').write_text(json.dumps(src,indent=2)+'\n',encoding='utf-8')
    control=run_dataset(src['rows'],'control')
    truth=next(r for r in control['records'] if (r['h'],r['a'],r['b'])==(0,src['a'],src['b']))
    selected=next((r for r in control['records'] if r['status']=='WITNESS'),None)
    gate=control['complete'] and truth['status']=='WITNESS' and selected is not None
    if gate:
        gate=selected['h']==0 and selected['reserve_decoded']==[src['inputs'][p] for p in S.RESERVE]
    actual=run_dataset(rows,'target') if gate else None
    files=[ROOT/'data/corpus.json',ENGINE,C.GENERATOR,HERE/'PLAN.md',Path(__file__),HERE/'source.json',HERE/'control.json']
    if actual is not None:
        files.append(HERE/'target.json')
    hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
    out=dict(hashes=hashes,gate_pass=bool(gate),actual_admitted=actual is not None,
             control_counts=control['status_counts'],target_counts=actual['status_counts'] if actual else None)
    (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
