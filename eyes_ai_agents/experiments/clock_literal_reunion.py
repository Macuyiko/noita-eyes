"""Ciphertext equality alone constrains relative phase, with universal no-doubles."""
import hashlib
import itertools
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
N=83


def transitions():
    table={}
    for d in range(N):
        for same in (False,True):
            table[d,same]=set()
        for a,b in itertools.product(range(N),repeat=2):
            ordinary={a,b}-{0}
            if ordinary & {1,81} or any((h+1)%N in ordinary for h in ordinary):
                continue
            same=a==(d+b)%N
            table[d,same].add((d+int(b==0)-int(a==0))%N)
    return table


def main():
    source=HERE.parent/'data/corpus.json'
    obj=json.loads(source.read_bytes())
    table=transitions()
    assert table[0,True]=={0} and table[0,False]=={0,1,82}
    assert table[1,True]==table[82,True]=={0}
    assert 2 in table[2,True]
    # A physical fork followed by a coalescing shared eye. Separate test of
    # the converse: offset two can persist through a long literal run.
    def emit(heads,phase):
        out=[]
        for h in heads:
            out.append((phase+h)%N)
            phase=(phase+1+(h==0))%N
        return out,phase
    assert emit([0,82],0)==([0,1],3)
    assert emit([2,0],0)==([2,1],3)
    assert emit([4]*50,0)[0]==emit([2]*50,2)[0]
    names=obj['names']; results=[]
    for a,b in itertools.combinations(names,2):
        possible={0}; reunions=[]; ambiguous=None
        for t,(x,y) in enumerate(zip(obj['full'][a][1:],obj['full'][b][1:]),1):
            after=set().union(*(table[d,x==y] for d in possible))
            assert after
            if len(possible)>1 and after=={0}: reunions.append(t)
            if ambiguous is None and 2 in after: ambiguous=t
            possible=after
        results.append(dict(pair=[a,b],forced_reunion_after_raw=reunions,first_possible_offset_two_after_raw=ambiguous))
    return dict(pairs=results,frame='common reset immediately before raw1; entries name cell just read',
                model='unkeyed necessary relaxation, head pair may vary with cell; no plaintext ties',
                physical_fixture='identity deck and heads {0,2,4,82}; initial phases specified in code',
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))})


if __name__=='__main__':
    print(json.dumps(main()))
