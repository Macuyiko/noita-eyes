"""Pre-fit finite-field, inverse/folding, split and exhaustive-score checks."""
import math
import random
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.primitive_difference import run as engine


def scalar_score(segments,table,quad,p):
    letters=[[int(table[d]) for d in row] for row in segments]
    counts=Counter(x for row in letters for x in row)
    length=sum(counts.values())
    size=len(p)
    gram=[]
    for row in letters:
        for i in range(len(row)-3):
            a,b,c,d=row[i:i+4]
            gram.append(float(quad[((a*size+b)*size+c)*size+d]))
    return math.fsum(gram)-math.fsum(count*math.log(count/(length*p[letter])) for letter,count in counts.items())


def main():
    rng=random.Random(2026102716)
    tested=0
    for prime in (5,7,11):
        parameters,tables=engine.key_tables(3,prime)
        segments=[np.array([rng.randrange(1,prime) for _ in range(length)],dtype=np.int64) for length in (9,12,15)]
        grams=np.array([row[i:i+4] for row in segments for i in range(len(row)-3)],dtype=np.int64)
        counts=np.bincount(np.concatenate(segments),minlength=prime).astype(np.int64)
        probabilities=np.array([.5,.3,.2])
        quad=np.array([math.log(.01+(i%19)/20) for i in range(3**4)],dtype=float)
        scores=engine.all_scores(tables,grams,counts,quad,probabilities)
        independent=[]
        for index,(root,offset) in enumerate(parameters):
            for d in range(1,prime):
                exponent=next(e for e in range(prime-1) if pow(root,e,prime)==d)
                assert tables[index,d]==((exponent+offset)%(prime-1))%3
            expected=scalar_score(segments,tables[index],quad,probabilities)
            assert math.isclose(scores[index],expected,abs_tol=1e-10)
            independent.append(expected)
            tested+=1
        assert int(np.argmax(scores))==max(range(len(independent)),key=lambda i:(independent[i],-i))
    lengths=dict(zip(engine.NAMES,[99,103,118,102,137,124,119,120,114]))
    for mode_index,mode in enumerate(engine.MODES):
        model=engine.build_model(mode)
        parameters,tables=engine.key_tables(model['size'])
        assert len(parameters)==3280
        assert 22 in engine.ROOTS and 60 in engine.ROOTS
        for root in engine.ROOTS:
            power=1
            seen={}
            for exponent in range(82):
                assert power not in seen
                seen[power]=exponent
                power=power*root%83
            assert power==1 and set(seen)==set(range(1,83))
        for h in (0,1):
            for index in range(2):
                plain,offset,band=engine.passage(model,lengths,h,index)
                assert band>=offset+1036-9*h and sum(map(len,plain.values()))==1036-9*h
            raw,plain,key,carriers,_,_,_=engine.plant(model,lengths,h,0,2026102716+9999+mode_index*10+h)
            coded=engine.deltas(raw,h)
            table=tables[parameters.index((key['g'],key['k']))]
            assert all([int(table[d]) for d in coded[name]]==plain[name] for name in engine.NAMES)
            for name in engine.NAMES:
                previous=raw[name][0] if h else 0
                output=[previous] if h else []
                for exponent in carriers[name]:
                    previous=(previous+pow(key['g'],exponent,83))%83
                    output.append(previous)
                assert output==raw[name]
            train,suffix=engine.splits(raw,coded,h)
            assert sum(map(len,train))==688-9*h and sum(map(len,suffix))==348
        invalid={name:[0,1,2,3,4] for name in engine.NAMES}
        assert engine.fit_evaluate(invalid,model,0)['status']=='STRUCTURALLY_INVALID_ZERO_DIFFERENCE'
    print('PASS:',tested,'tiny field keys/scalar scores;40root bijections;fixed folding;all resource preflights;8full forward/inverse/split checks')


if __name__=='__main__':
    main()
