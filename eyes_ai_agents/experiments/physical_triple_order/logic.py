"""Preflight local Boolean relations for the next full physical fitter."""
import hashlib
import itertools
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent


def truth(clauses,values):return all(any(values[abs(lit)-1]==(lit>0) for lit in c) for c in clauses)


def update_clauses(a,b,previous,after):
    return [[-a,b,after],[a,-b,-after],[a,b,-previous,after],[a,b,previous,-after],
            [-a,-b,-previous,after],[-a,-b,previous,-after]]


def legality_witness(blank_a,blank_b,before,after,witness):
    return [[-witness,-blank_a,blank_b],[-witness,blank_a,-blank_b],
            [-witness,before,after],[-witness,-before,-after]]


def main():
    update=0;witnesses=0;head_cases=0
    for values in itertools.product((False,True),repeat=4):
        a,b,old,new=values;assert truth(update_clauses(1,2,3,4),values)==(new==(a if a!=b else old));update+=1
    for values in itertools.product((False,True),repeat=5):
        a,b,old,new,w=values;assert truth(legality_witness(1,2,3,4,5),values)==((not w) or (a==b and old!=new));witnesses+=1
    for n in (4,5,6,9):
        heads=itertools.permutations(range(n)) if n<9 else [tuple(range(9))]
        for head in heads:
            blank=set(head[:3]);before={c:i for i,c in enumerate(head)}
            for positions in itertools.combinations(range(n),3):
                selected=set(head[i] for i in positions);after_head=tuple(c for c in head if c in selected)+tuple(c for c in head if c not in selected)
                after={c:i for i,c in enumerate(after_head)}
                changed=any((a in blank)==(b in blank) and (before[a]<before[b])!=(after[a]<after[b]) for a,b in itertools.combinations(range(n),2))
                forbidden={tuple(range(k))+tuple(range(3,6-k)) for k in range(4) if 3-k<=n-3}
                assert changed==(positions not in forbidden);head_cases+=1
    out={'status':'PASS','update_truth_rows':update,'witness_truth_rows':witnesses,'head_target_cases':head_cases,
         'n9_forbidden_positions':[[0,1,2],[0,1,3],[0,3,4],[3,4,5]],
         'code_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    (HERE/'logic_preflight.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))


if __name__=='__main__':main()
