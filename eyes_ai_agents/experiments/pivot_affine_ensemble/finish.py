import collections
import copy
import hashlib
import importlib.util
import json
import sys
import time
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
PRIMARY=HERE/'run.py'
spec=importlib.util.spec_from_file_location('fixed_pipeline',PRIMARY)
P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P);S=P.S


def main():
    name=sys.argv[1];assert name in ('target','matched_control')
    path=HERE/f'{name}.json';base=json.loads(path.read_bytes());records=copy.deepcopy(base['records'])
    if name=='target':
        full=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];rows=[full[n] for n in S.NAMES]
    else:
        rows=json.loads((HERE/'matched_source.json').read_bytes())['rows']
    assert S.digest(rows)==base['rows_sha256']
    eligible=[(r['a'],r['b']) for r in records if r['status'] in ('UNPROCESSED_BUDGET','UNKNOWN_BUDGET')]
    request=dict(base_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),eligible=eligible,wall_cap=600)
    request_path=HERE/f'{name}_finish_request.json';request_path.write_text(json.dumps(request,indent=2)+'\n',encoding='utf-8')
    started=time.monotonic();changed=[];new_keys=[];native=0
    for r in records:
        if (r['a'],r['b']) not in eligible:
            continue
        remaining=600-(time.monotonic()-started)
        if remaining<=0:
            break
        ev=P.M.pair_rows(rows,r['a'],r['b'],0);train=[[pair for raw,pair in ev[p]] for p in S.TRAIN]
        r['binding_sha256']=S.digest(train)
        if r['status']=='UNPROCESSED_BUDGET':
            prefix=P.M.C.solve([rr[:40] for rr in train],13,seconds=min(5,remaining));r['native_prefix']=prefix
            if prefix['status']=='INFEASIBLE':
                r['status']='PREFIX_INFEASIBLE';changed.append([r['a'],r['b']]);native+=1
                continue
        remaining=600-(time.monotonic()-started)
        if remaining<=0:
            r['status']='UNKNOWN_BUDGET';break
        keys=P.E.enumerate_keys(train,13,seconds=min(60,remaining),key_cap=128);r['key_enumeration']=keys
        if keys['complete'] and not keys['decks']:
            r['status']='FULL_INFEASIBLE'
        elif keys['decks']:
            r['status']='TRAIN_KEYS';new_keys.append(r)
        else:
            r['status']='UNKNOWN_ENUM'
        changed.append([r['a'],r['b']]);native+=1
    new_freeze=S.digest([dict(a=r['a'],b=r['b'],decks=r['key_enumeration']['decks']) for r in new_keys])
    for r in new_keys:
        labels=[((v-r['b'])*pow(r['a'],-1,83))%83 for v in range(83)];decodes=[]
        for deck in r['key_enumeration']['decks']:
            train=S.decode([rows[p] for p in S.TRAIN],labels,deck);assert train is not None
            reserve=S.decode([rows[p] for p in S.RESERVE],labels,deck)
            decodes.append(dict(deck=deck,train=train,reserve=reserve,key_sha256=S.digest(dict(labels=labels,deck=deck))))
        r['frozen_key_decodes']=decodes;valid=any(x['reserve'] is not None for x in decodes)
        r['status']=(('WITNESS_COMPLETE' if r['key_enumeration']['complete'] else 'WITNESS_INCOMPLETE') if valid else
                     ('RESERVE_REJECTED' if r['key_enumeration']['complete'] else 'UNKNOWN_ENUM'))
    survivors=[];frozen=[]
    for r in records:
        if r.get('key_enumeration',{}).get('decks'):
            frozen.append(dict(a=r['a'],b=r['b'],decks=r['key_enumeration']['decks']))
        for saved in r.get('frozen_key_decodes',[]):
            if saved['reserve'] is not None:
                labels=[((v-r['b'])*pow(r['a'],-1,83))%83 for v in range(83)]
                survivors.append(dict(a=r['a'],b=r['b'],deck=saved['deck'],full_decoded=S.decode(rows,labels,saved['deck'])))
    counts=dict(collections.Counter(r['status'] for r in records))
    complete=not any(k.startswith(('UNKNOWN','UNPROCESSED')) or k=='WITNESS_INCOMPLETE' for k in counts)
    out=dict(name=name+'_finished',rows_sha256=base['rows_sha256'],records=records,freeze_sha256=S.digest(frozen),
             survivors=survivors,status_counts=counts,complete=complete,native_configs=base['native_configs']+native,
             elapsed_seconds=base['elapsed_seconds']+time.monotonic()-started)
    combined_path=HERE/f'{name}_finished.json';combined_path.write_text(json.dumps(out,separators=(',',':'))+'\n',encoding='utf-8')
    files=[path,request_path,combined_path,PRIMARY,HERE/'FINISH_PLAN.md',Path(__file__)]
    meta=dict(hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
              changed=changed,new_candidate_freeze_sha256=new_freeze,additional_seconds=time.monotonic()-started,
              complete=complete,status_counts=counts)
    (HERE/f'{name}_finish_result.json').write_text(json.dumps(meta,indent=2)+'\n',encoding='utf-8')
    print(name,'completion',meta['additional_seconds'],counts,'keys',len(survivors),flush=True)


if __name__=='__main__':
    main()
