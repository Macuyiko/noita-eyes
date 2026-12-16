import hashlib
import itertools
import json
import sys
import time
from collections import Counter
from pathlib import Path

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
PRIOR=BASE/'omit_prev_rank_transient'
sys.path.insert(0,str(PRIOR))
from bound import solve
sys.path.insert(0,str(BASE/'cluster1_r3_screen'))
from calibrate import CORPUS_JSON, OPS_BIN, OPS_JSON, build_n1048_G, compose, rot


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def all_rules():
    blob=OPS_BIN.read_bytes()
    meta=json.loads(OPS_JSON.read_text())
    names={name:list(blob[i*83:(i+1)*83]) for i,name in enumerate(meta['names'][:meta['ncore']])}
    piles=[j for residue in range(3) for j in range(residue,83,3)]
    for k in (27,37):
        for stride in range(1,83):
            a=rot(stride)
            rules=[(label,build_n1048_G(label,stride)) for label in ('REV_TAIL','FARO82','MONGEAN','INV83')]
            rules.extend([
                ('faro41t_post',compose(a,names['faro 41 top'])),
                ('milk_a_post',compose(a,names['milk a'])),
                ('rev_K_post',compose(a,list(range(k-1,-1,-1))+list(range(k,83)))),
                ('piles3_post',compose(a,piles)),
            ])
            seen=set()
            for label,b in rules:
                if compose(a,b)==compose(b,a) or tuple(b) in seen:
                    continue
                seen.add(tuple(b))
                yield dict(label=f'{label}|s{stride}|K{k}',K=k,stride=stride,trigger=b)


def repeat_cuts(left,right):
    assert len(left)==len(right)
    assert len(set(left))==len(set(right))==len(set(zip(left,right)))
    return [cut for cut in range(len(left)+1)
            if all(set(row[:cut]).isdisjoint(row[cut:]) for row in (left,right))]


def check_theorem():
    total=0
    cross=0
    compatible=0
    for n in (4,5):
        for a,b in itertools.permutations(range(n),2):
            for trigger in (list(range(n))[::-1],list(range(n))):
                for word in itertools.product(range(n-1),repeat=5):
                    deck=list(range(n))
                    prev=[a,b]
                    rows=[[],[]]
                    differences=[]
                    for t,rank in enumerate(word):
                        slots=[rank+(rank>=deck.index(x)) for x in prev]
                        if slots[0]!=slots[1]:
                            differences.append(t)
                        prev=[deck[p] for p in slots]
                        for row,card in zip(rows,prev):
                            row.append(card)
                        deck=[deck[j] for j in trigger] if rank==0 else deck[1:]+deck[:1]
                    d=len(differences)
                    assert differences==list(range(d))
                    crossing=any(set(row[:d]) & set(row[d:]) for row in rows)
                    if len(set(rows[0]))==len(set(rows[1]))==len(set(zip(*rows))):
                        assert not crossing
                        compatible+=1
                    cross+=crossing
                    total+=1
    assert compatible and cross
    return dict(traces=total,isomorphic=compatible,repeat_crossings=cross)


def main():
    raw=CORPUS_JSON.read_bytes()
    full=json.loads(raw)['full']
    assert sum(map(len,full.values()))==1036
    old_bytes=(PRIOR/'result.json').read_bytes()
    prev_bounds=(PRIOR/'bound.json').read_bytes()
    old,prior=map(json.loads,(old_bytes,prev_bounds))
    assert old['corpus_sha256']==prior['corpus_sha256']==sha(raw)
    assert prior['input_sha256']==sha(old_bytes)
    windows={'H5':[full['W1'][29:57],full['E2'][34:62]],
             'W1S':[full['W1'][33:66],full['W1'][63:96]]}
    cuts={k:repeat_cuts(*pair) for k,pair in windows.items()}
    rules=list(all_rules())
    assert Counter(r['K'] for r in rules)=={27:655,37:655}
    lookup={r['label']:r for r in rules}
    assert all(item['rule']==lookup[item['rule']['label']] for item in old['eyes']['records'])
    tiny=check_theorem()
    records=[]
    start=time.perf_counter()
    for rule in rules:
        bounds={}
        for name,rows in windows.items():
            p=solve(rows,rule['K'],rule['stride'],rule['trigger'],100000)
            length=p['max_observed']
            if rule['label'] in prior['trials']:
                match=prior['trials'][rule['label']][name]
                assert p['exhausted']==match['exhausted'] and length==match['max_observed']
            possible=[d for d in cuts[name] if d<=length or not p['exhausted']]
            bounds[name]=dict(max_local=length,nodes=p['nodes'],complete=p['exhausted'],cuts=possible)
        records.append(dict(rule=rule,bounds=bounds))
    count=Counter(tuple(max(r['bounds'][k]['cuts']) for k in windows) for r in records)
    out=dict(corpus_sha256=sha(raw),code_sha256=sha(Path(__file__).read_bytes()),
             engine_sha256=sha((PRIOR/'bound.py').read_bytes()),prior_sha256=sha(old_bytes),
             prior_bounds_sha256=sha(prev_bounds),ops_sha256=sha(OPS_BIN.read_bytes()),
             ops_meta_sha256=sha(OPS_JSON.read_bytes()),cuts=cuts,tiny=tiny,records=records,
             counts=[dict(max_cut=list(pair),rules=n) for pair,n in sorted(count.items())],
             seconds=time.perf_counter()-start)
    (HERE/'result.json').write_text(json.dumps(out,separators=(',',':'))+'\n',encoding='utf-8')
    print('cuts',cuts,'counts',out['counts'],'tiny',tiny,'seconds',out['seconds'],flush=True)


if __name__=='__main__':
    main()
