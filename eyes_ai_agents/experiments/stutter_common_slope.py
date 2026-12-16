"""Common slope, independently variable offsets for every plaintext letter."""
from pathlib import Path
import hashlib
import json
import random
import numpy as np
from numba import njit

HERE = Path(__file__).resolve().parent
P = 83

@njit
def reduce_rows(eqs,inv,p):
    pivot = 0
    cols = []
    for c in range(eqs.shape[1]):
        k = pivot
        while k<len(eqs) and not eqs[k,c]:
            k += 1
        if k==len(eqs):
            continue
        r = eqs[k].copy()
        eqs[k] = eqs[pivot]
        r = r*inv[r[c]]%p
        for j in range(len(eqs)):
            if j!=pivot and eqs[j,c]:
                eqs[j] = (eqs[j]-eqs[j,c]*r)%p
        eqs[pivot] = r
        cols.append(c)
        pivot += 1
    return cols

def check(words,rows,slope):
    alphabet = sorted(set(''.join(words)))
    k = len(alphabet)
    origins = []
    equations = []
    for word,row in zip(words,rows):
        # Before read t, position = slope**t * entry_position + accumulated offsets.
        d = np.zeros(2*k,dtype=np.int64)
        multiplier = 1
        seen = {}
        for letter,card in zip(word,row):
            i = alphabet.index(letter)
            expr = -d.copy()
            expr[i] += 1
            expr = expr*pow(multiplier,-1,P)%P
            if card in seen:
                equations.append((expr-seen[card])%P)
            seen[card] = expr
            multiplier = multiplier*slope%P
            d = d*slope%P
            d[k+i] += 1
        origins.append(seen)
    mat = np.array(equations)
    pivots = reduce_rows(mat,np.array([0]+[pow(i,-1,P) for i in range(1,P)]),P)
    # Express all unknown heads and offsets in the free variables.
    free = sorted(set(range(2*k))-set(pivots))
    basis = np.zeros((2*k,len(free)),dtype=np.int64)
    basis[free,np.arange(len(free))] = 1
    basis[pivots] = -mat[:len(pivots),free]%P
    for names,vectors in [(alphabet,basis[:k])]+[(list(o),np.array(list(o.values()))@basis%P) for o in origins]:
        seen = {}
        for name,v in zip(names,vectors):
            key = tuple(v)
            if key in seen:
                return dict(nullity=len(free),collision=[seen[key],name])
            seen[key] = name
    return dict(nullity=len(free),collision=None)

def main():
    src = HERE.parent/'data/corpus.json'
    prior = HERE/'stutter_fixed_continuations.json'
    data = json.loads(src.read_bytes())['full']
    assert sum(map(len,data.values()))==1036
    rows = [data[k][1:] for k in ('E1','W1')]
    paths = [src,prior,Path(__file__)]
    recs,plants = [],[]
    rng = random.Random(1673)
    for i,rec in enumerate(json.loads(prior.read_bytes())['records']):
        if not rec['full_checks'].get('individual'):
            continue
        path = HERE/'english_grimm_source'/('en_'+rec['profile']+'.txt')
        paths.append(path)
        text = path.read_text(encoding='utf-8').strip()
        off = rec['positions'][1::2]
        if rec['reverse']:
            off.reverse()
        words = [text[t-24:t-24+len(row)] for t,row in zip(off,rows)]
        alpha = sorted(set(''.join(words)))
        slope = (1 if not plants else rng.randrange(1,P))
        shifts = {c:rng.randrange(P) for c in alpha}
        heads = dict(zip(alpha,rng.sample(range(P),len(alpha))))
        roots = [rng.sample(range(P),P) for _ in words]
        cards = []
        for word,deck in zip(words,roots):
            row = []
            for c in word:
                row.append(deck[heads[c]])
                after = deck.copy()
                for x,value in enumerate(deck):
                    after[(slope*x+shifts[c])%P] = value
                deck = after
            cards.append(row)
        assert check(words,cards,slope)['collision'] is None
        plants.append([slope,shifts,heads,roots])
        recs.append(dict(case=i,slopes=[check(words,rows,s) for s in range(1,P)]))
    out = dict(records=recs,plant_keys_sha256=hashlib.sha256(json.dumps(plants).encode()).hexdigest(),
               scope='E1/W1 bodies raw1:end, 40 previously exposed source pairs. Forced collisions only.',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))
    print(len(recs),sum(r['collision'] is None for rec in recs for r in rec['slopes']), sorted(set(r['nullity'] for rec in recs for r in rec['slopes'])))
if __name__=='__main__':
    main()
