"""Bounded exact search over private cyclic cuts of one master lower deck."""
import itertools
import json
import random
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching

from clock_width import ROOT, primitive_words, schedule_costs
from local_width import physical, sha


def matching(domains, n):
    a = np.array([[bool(d & (1 << j)) for j in range(n)] for d in domains])
    slots = maximum_bipartite_matching(csr_matrix(a), perm_type='column')
    return list(map(int,slots)) if min(slots)>=0 else None


def masks(matrix, k):
    packed = np.packbits(matrix <= k, axis=1, bitorder='little')
    return [int.from_bytes(row.tobytes(),'little') for row in packed]


def search(matrices, k, budget):
    n = len(matrices[0])
    full = (1<<n)-1
    rows = [masks(m,k) for m in matrices]
    if any(min(r)==0 or matching(r,n) is None for r in rows):
        return 'private_fail',0,None
    order = sorted(range(len(rows)),key=lambda p:sum(m.bit_count() for m in rows[p]))
    # For cut d the physical slot is master_slot+d modulo n.
    choices = {p:[[(m>>d | m<<(n-d)) & full for m in rows[p]] for d in range(n)]
               for p in order[1:]}
    cuts = [0]*len(rows)
    nodes = 0

    def visit(level, domains):
        nonlocal nodes
        if nodes >= budget:
            raise TimeoutError
        nodes += 1
        if level==len(order):
            assignment = matching(domains,n)
            return (cuts.copy(),assignment) if assignment is not None else None
        p = order[level]
        by_size = sorted(range(n), key=lambda i:domains[i].bit_count()*rows[p][i].bit_count())
        for d, candidate in enumerate(choices[p]):
            if any(not(domains[i]&candidate[i]) for i in by_size):
                continue
            updated = [a&b for a,b in zip(domains,candidate)]
            cuts[p] = d
            found = visit(level+1,updated)
            if found is not None:
                return found
        return None
    try:
        result=visit(1,rows[order[0]])
    except TimeoutError:
        return 'capped',nodes,None
    return ('sat' if result else 'no'),nodes,result


def replay(rows,word,result,k,n):
    cuts,assignment=result
    top=rows[0][0]
    labels=[v for v in range(n+1) if v!=top]
    for cards,cut in zip(rows,cuts):
        deck=[top]+[None]*n
        for c,s in zip(labels,assignment):
            deck[1+(s+cut)%n]=c
        for t,c in enumerate(cards[1:]):
            h=deck.index(c)-1
            assert 0<=h<k
            deck=physical(deck,h,word[t%len(word)])
            assert deck[0]==c


def calibration():
    rng=random.Random(1367)
    for n in (4,82):
        for _ in range(6):
            k=2 if n==4 else 12
            lower=rng.sample(range(1,n+1),n)
            word=(0,1,1)
            rows=[]
            for _ in range(4):
                cut=rng.randrange(n)
                deck=[0]+lower[cut:]+lower[:cut]
                cards=[0]
                for t in range(60):
                    deck=physical(deck,rng.randrange(k),word[t%3])
                    cards.append(deck[0])
                rows.append(cards)
            m=schedule_costs(rows,word,n)
            status,_,result=search(m,k,10000)
            assert status=='sat'
            replay(rows,word,result,k,n)
            if n==4:
                for width in range(1,5):
                    expected=any(all(any(all(mat[i,(s+d)%n]<=width for i,s in enumerate(perm))
                                             for d in range(n)) for mat in m)
                                 for perm in itertools.permutations(range(n)))
                    assert (search(m,width,10000)[0]=='sat')==expected


def census(rows):
    output={}
    for word in primitive_words(8):
        matrices=schedule_costs(rows,word,82)
        for k in [37,41]:
            status,nodes,result=search(matrices,k,1000)
            if result:
                replay(rows,word,result,k,82)
            output.setdefault(k,[]).append(dict(word=''.join(map(str,word)),status=status,nodes=nodes,
                                                witness=result))
    return output


if __name__=='__main__':
    calibration()
    path=ROOT/'data/corpus.json'
    panels=[row[1:] for row in json.loads(path.read_text())['full'].values()]
    labels=[v for v in range(83) if v!=66]
    rng=random.Random(1366)
    control=[]
    for row in panels:
        mapping=dict(zip(labels,rng.sample(labels,len(labels))))
        mapping[66]=66
        control.append([mapping[x] for x in row])
    reports={name:census(rows) for name,rows in [('actual',panels),('control',control)]}
    counts={name:{k:dict(Counter(v['status'] for v in run)) for k,run in report.items()}
            for name,report in reports.items()}
    output=dict(counts=counts,reports=reports,coords='raw2:end with top raw1',
                corpus_sha256=sha(path),code_hashes={f:sha(Path(__file__).with_name(f)) for f in
                ['panel_cuts.py','clock_width.py','local_width.py']})
    Path(__file__).with_suffix('.json').write_text(json.dumps(output))
    print(counts)
