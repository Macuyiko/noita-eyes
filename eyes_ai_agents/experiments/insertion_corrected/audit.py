"""Independent compiler and parity-certificate checker; standard library only."""
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
WINDOWS=[(2,39,2,74,32),(6,57,8,58,33),(6,68,7,71,34),(0,33,1,33,17)]
assert sum(map(len,full.values()))==1036 and list(full)==NAMES


def compile_independent(rows,H,offset,allow_center,windows):
    # Put each static reserve token at a literal canonical physical slot.
    # Swapping center with emitted card tracks token ownership, independently
    # of the compiler's card->token dictionary update.
    initial=[H]+[x for x in range(83) if x!=H]
    events=[];structural=[]
    for p,row in enumerate(rows):
        deck=initial[:];records=[]
        for i,c in enumerate(row):
            slot=deck.index(c)
            token=None if slot==0 else initial[slot]
            if slot==0 and not allow_center:
                structural.append(dict(kind='FORBIDDEN_IDENTITY',cell=[p,i]))
            if slot:
                deck[0],deck[slot]=deck[slot],deck[0]
            earlier=[j for j,e in enumerate(records) if token is not None and e['token']==token]
            start=earlier[-1]+1 if earlier else 0
            between={e['token'] for e in records[start:] if e['token'] is not None}
            records.append(dict(token=token,repeat=bool(earlier),between=between))
        events.append(records)
    graph={x:{x} for x in range(83) if x!=H};pairs=[]
    for a,s,b,t,n in windows:
        for j in range(1,n):
            ca=(a,s+j-offset);cb=(b,t+j-offset)
            left=events[ca[0]][ca[1]];right=events[cb[0]][cb[1]]
            x,y=left['token'],right['token'];pairs.append((ca,cb))
            if (x is None)!=(y is None):
                structural.append(dict(kind='IDENTITY_MISMATCH',cells=[list(ca),list(cb)]))
            elif x is not None:
                graph[x].add(y);graph[y].add(x)
    groups=[];todo=set(graph)
    while todo:
        component={min(todo)}
        while True:
            more=component|set().union(*(graph[x] for x in component))
            if more==component:
                break
            component=more
        groups.append(sorted(component));todo-=component
    groups.sort(key=lambda x:x[0])
    column={x:j for j,g in enumerate(groups) for x in g}
    equations=[]
    for ca,cb in pairs:
        left=events[ca[0]][ca[1]];right=events[cb[0]][cb[1]]
        if not(left['repeat'] and right['repeat']):
            continue
        A,B=left['between'],right['between'];delta=len(A)-len(B)
        coeff=[0]*len(groups)
        for x in A:
            coeff[column[x]]+=1
        for x in B:
            coeff[column[x]]-=1
        coeff[column[left['token']]]+=delta
        equations.append(dict(cells=[list(ca),list(cb)],coefficients=coeff,rhs=delta))
    return groups,equations,structural


total=0
for filename,allow_center in [('result.json',False),('identity.json',True),('ablation.json',True)]+[
        (f'subset_{mask}.json',True) for mask in range(1,7)]:
    receipt=json.loads((HERE/filename).read_bytes())
    for name,value in receipt['hashes'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==value
    assert len(receipt['results'])==167
    windows=[tuple(x) for x in receipt['windows']]
    if filename.startswith('subset_'):
        mask=int(filename[7:-5])
        expected=[WINDOWS[i] for i in range(3) if mask>>i&1]
    else:
        expected=WINDOWS[:3] if filename=='ablation.json' else WINDOWS
    assert windows==expected
    seen=set()
    for case in receipt['results']:
        offset=case['payload_raw_offset'];H=case['H']
        assert offset in (0,1,2) and 0<=H<83
        assert (offset,H) not in seen;seen.add((offset,H))
        rows=[full[p][offset:] for p in NAMES]
        groups,equations,structural=compile_independent(rows,H,offset,allow_center,windows)
        p=case['problem'];cert=case['certificate']
        assert p['components']==groups and p['equations']==equations and p['structural']==structural
        if cert['status']=='STRUCTURAL':
            assert structural and cert['witness'] in structural
        elif cert['status']=='PARITY_CONTRADICTION':
            assert cert['status']=='PARITY_CONTRADICTION' and not structural
            coefficients=[0]*len(groups);rhs=0
            assert len(set(cert['rows']))==len(cert['rows'])
            for i in cert['rows']:
                eq=equations[i]
                coefficients=[a+b for a,b in zip(coefficients,eq['coefficients'])]
                rhs+=eq['rhs']
            assert all(c%2==0 for c in coefficients) and rhs%2==1
        else:
            assert cert['status']=='NO_PARITY_CONTRADICTION' and not structural
            # Dense GF2 elimination rather than the producer's integer masks.
            matrix=[[x%2 for x in e['coefficients']]+[e['rhs']%2] for e in equations]
            rank=0
            for col in range(len(groups)):
                pivot=next((i for i in range(rank,len(matrix)) if matrix[i][col]),None)
                if pivot is None:
                    continue
                matrix[rank],matrix[pivot]=matrix[pivot],matrix[rank]
                for i in range(rank+1,len(matrix)):
                    if matrix[i][col]:
                        matrix[i]=[a^b for a,b in zip(matrix[i],matrix[rank])]
                rank+=1
            assert not any(not any(row[:-1]) and row[-1] for row in matrix)
            assert cert['rank']==rank and cert['free']==len(groups)-rank
        total+=1
    assert seen=={(o,H) for o in (0,1) for H in range(83)}|{(2,66)}
print('PASS:',total,'full-corpus center cases; independent compiler and exact odd-row certificates')
