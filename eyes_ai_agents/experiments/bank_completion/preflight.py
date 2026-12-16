"""Conditional tiny oracles and fixed-truth full model replay, not recovery."""
import itertools
import json
import random
from pathlib import Path
from ortools.sat.python import cp_model
import inputs
import model


def literal(deck,k,row):
    d=list(deck);out=[]
    for c in row:
        i=d.index(c)
        if i==k:return None
        out.append(i);d.pop(i);d.insert(k,c)
    return out


def oracle(rows,H,left):
    for deck in itertools.permutations(range(4)):
        for k in range(4):
            if deck[k]!=H:continue
            if left is not None and set(deck[:k])!=set(left):continue
            values=[literal(deck,k,row) for row in rows]
            if any(v is None for v in values):continue
            if len(set(x for row in values for x in row))<=2:return True
    return False


def main():
    out=Path(__file__).resolve().parent/'results';out.mkdir(exist_ok=True)
    rng=random.Random(2026103085);tiny=[]
    for i in range(32):
        deck=rng.sample(range(4),4);k=rng.randrange(4)
        if k>1:deck=deck[::-1];k=3-k
        H=deck[k];left=sorted(deck[:k]);rows=[]
        if i%2==0:
            S=rng.sample([p for p in range(4) if p!=k],2)
            for _ in range(3):
                d=list(deck);row=[]
                for _ in range(9):c=d.pop(rng.choice(S));d.insert(k,c);row.append(c)
                rows.append(row)
        else:
            for _ in range(3):
                row=[rng.randrange(4)]
                for _ in range(8):row.append(rng.choice([x for x in range(4) if x!=row[-1]]))
                rows.append(row)
        for mode in ['H','HB']:
            supplied=left if mode=='HB' else None
            expected=oracle(rows,H,supplied)
            fit=model.solve_built(model.build(rows,4,2,[],H,supplied),i,7)
            assert fit['status'] in ['OPTIMAL','FEASIBLE','INFEASIBLE'] and bool(fit['key'])==expected
            if fit['key']:
                key=fit['key'];assert key['deck'][key['depth']]==H
                if supplied is not None:assert set(key['deck'][:key['depth']])==set(supplied)
                for row,returned in zip(rows,key['prefix_slots']):
                    assert literal(key['deck'],key['depth'],row)==returned and set(returned)<=set(key['active'])
            tiny.append({'index':i,'mode':mode,'rows':rows,'H':H,'left':supplied,'oracle':expected,'fit':fit})
    full=[]
    for c in inputs.cases():
        truth=c['truth']['key'];mirror=truth['depth']>41
        deck=truth['deck'][::-1] if mirror else truth['deck'];k=82-truth['depth'] if mirror else truth['depth']
        support=[82-p if mirror else p for p in truth['active']]
        for mode in ['H','HB']:
            built=model.build(c['prefixes'],83,26,c['alignments'],c['H'],c['left'] if mode=='HB' else None)
            assert built[-1]==c['baseline_proto_sha256']
            m,p,depth,active,slots,counts,base=built
            for position,card in enumerate(deck):m.Add(p[card]==position)
            m.Add(depth==k)
            for j,a in enumerate(active):m.Add(a==int(j in support))
            fit=model.solve_built(built,c['seed'],60)
            assert fit['key'] and fit['key']['deck']==deck and fit['key']['depth']==k
            for row,returned in zip(c['prefixes'],fit['key']['prefix_slots']):assert literal(deck,k,row)==returned
            full.append({'name':c['name'],'mode':mode,'source_hashes':c['source_hashes'],'fit':fit})
            print('FIXED_TRUTH',c['name'],mode,fit['status'],flush=True)
    report={'tiny_cases':tiny,'full_fixed_truth':full,'scope':'64conditional oracles and8suppliedFULLkey replay checks;NOTunknown-order recovery.'}
    with (out/'preflight.json').open('x',encoding='utf-8') as f:json.dump(report,f,indent=2)
    print('PREFLIGHTPASS64tinyconditionalsystems+8fullfixedtruths; no recovery claim.',flush=True)


if __name__=='__main__':main()
