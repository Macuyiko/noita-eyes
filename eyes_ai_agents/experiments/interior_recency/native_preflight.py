"""Exact tiny full-model existence checks before any full-size fit."""
import itertools
import json
import random
from pathlib import Path
import mechanics
import model


def oracle(rows):
    for deck in itertools.permutations(range(4)):
        for k in range(4):
            support=set()
            for row in rows:
                value=mechanics.literal(deck,k,row)
                if value is None:break
                support.update(value[0])
                if len(support)>2:break
            else:return True
    return False


def main():
    result={'mechanics':mechanics.preflight(),'cases':[]}
    rng=random.Random(20261030791)
    for i in range(32):
        if i%2==0:
            deck=rng.sample(range(4),4);k=rng.randrange(4)
            active=rng.sample([p for p in range(4) if p!=k],2)
            rows=[]
            for _ in range(3):
                d=list(deck);row=[]
                for _ in range(9):
                    pos=rng.choice(active);c=d.pop(pos);d.insert(k,c);row.append(c)
                rows.append(row)
        else:
            rows=[]
            for _ in range(3):
                row=[rng.randrange(4)]
                for _ in range(8):row.append(rng.choice([c for c in range(4) if c!=row[-1]]))
                rows.append(row)
        expected=oracle(rows)
        fit=model.solve(rows,4,2,i)
        assert fit['status'] in ['OPTIMAL','FEASIBLE','INFEASIBLE'],fit['status']
        assert bool(fit['key'])==expected
        if fit['key']:
            key=fit['key']
            for row,expected_slots in zip(rows,key['prefix_slots']):
                actual=mechanics.literal(key['deck'],key['depth'],row)
                assert actual and actual[0]==expected_slots and set(actual[0])<=set(key['active'])
        result['cases'].append({'index':i,'rows':rows,'oracle':expected,'fit':fit})
    zero=model.solve([[0,1]],4,2,17,wall=0,deterministic=0)
    assert zero['status']=='UNKNOWN' and zero['key'] is None
    quick=model.solve([[0,1]],4,2,18,wall=7,deterministic=7)
    assert quick['key']
    result['budget_tests']={'zero':zero,'quick':quick}
    out=Path(__file__).resolve().parent/'results';out.mkdir(exist_ok=True)
    with (out/'preflight.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2)
    print('PASS native32 oracle cases:',sum(c['oracle'] for c in result['cases']),'SAT;',sum(not c['oracle'] for c in result['cases']),'UNSAT; zero/quick budgets pass.')


if __name__=='__main__':main()
