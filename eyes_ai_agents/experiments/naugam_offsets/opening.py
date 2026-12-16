"""Audit the first-input-only explanation with swap support certificates."""
from hashlib import sha256
from itertools import combinations, permutations
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]


def facts(header,values):
    # At each common probe slot at most one swap acts on its head
    # endpoint, and at most one on its partner endpoint.
    if len(set(values))==len(values)==3:
        return any(a==b for a,b in zip(header,values))
    if len(values)==2 and values[0]!=values[1]:
        return bool(set(values)&set(header))
    return True


def main():
    # Enumerate physical first moves followed by every common probe
    # in the common-coordinate deck. Common updates only permute probes.
    for p in (3,5,7):
        for count in (2,3):
            for heads in permutations(range(p),count):
                for d in range(p):
                    decks=[]
                    for i in heads:
                        a=list(range(p))
                        j=(i+d)%p
                        a[i],a[j]=a[j],a[i]
                        decks.append(a)
                    for values in zip(*decks,strict=True):
                        assert facts(heads,values)
    source=ROOT/"data/corpus.json"
    rows=json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    result=[]
    cohorts=(("E1","W1","E2"),("W2","W3"),("E4","W4","E5"))
    for group in cohorts:
        headers=[rows[n][0] for n in group]
        n=min(len(rows[k]) for k in group)
        failure=[]
        first_difference=None
        for i in range(1,n):
            values=[rows[k][i] for k in group]
            if len(set(values))>1 and first_difference is None:
                first_difference=[i,values]
            if not facts(headers,values):
                failure.append([i,values])
        print(group,headers,"first difference",first_difference,"first impossible",failure[0])
        result.append(dict(group=group,headers=headers,first_difference=first_difference,
                           first_impossible=failure[0]))
    paths=(source,Path(__file__))
    payload=dict(cases=result,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                     for p in paths})
    (HERE/"opening.json").write_text(json.dumps(payload,indent=2)+"\n")


if __name__=="__main__":
    main()
