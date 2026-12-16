import hashlib
import itertools as it
import json
import random
import time
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def step(key,h,d,s):
    deck=key[:];deck[h],deck[(h+d)%len(deck)]=deck[(h+d)%len(deck)],deck[h]
    return deck[-s:]+deck[:-s]if s else deck


def main():
    start=time.monotonic();cases=[];total=0
    for n in [3,5,7,9,11]:
        roots=[list(range(n)),random.Random(874000+n).sample(range(n),n)];count=0;pairs=0;masks=0
        for mask in range(1<<n):
            read=[h for h in range(n)if mask>>h&1]
            if not read or any((h+1)%n in read for h in read):continue
            masks+=1
            for s in range(n):
                d=(1-s)%n
                for key in roots:
                    for a,b in it.combinations(read,2):
                        A=step(key,a,d,s);B=step(key,b,d,s);pairs+=1
                        common={A[h]for h in read}&{B[h]for h in read}
                        for card in common:
                            count+=1
                            assert A.index(card)==B.index(card)
                            assert key.index(card)not in {a,b,(a+d)%n,(b+d)%n}
            if time.monotonic()-start>30:raise RuntimeError('Finite-check guard30s')
        total+=count;cases.append(dict(n=n,roots=roots,read_sets=masks,branch_pairs=pairs,common_second_cases=count))
    key=list(range(5));read={0,1,2};words=[[0,2],[1,1]];rows=[]
    for word in words:
        deck=key[:];row=[]
        for h in word:row.append(deck[h]);deck=step(deck,h,4,2)
        rows.append(row)
    assert rows==[[0,4],[1,4]]and words[0][1]!=words[1][1]
    assert all(a!=b for row in rows for a,b in zip(row,row[1:]))
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    raw=json.loads(corpus.read_bytes());names=raw['names'];panels=[raw['full'][n]for n in names]
    assert sum(map(len,panels))==1036
    first=[row[0]for row in panels];second=[row[1]for row in panels]
    assert len(set(first))==9 and second==[66]*9
    result=dict(status='PASS',cases=cases,total_common_second_cases=total,
        counterexample=dict(parameter=[5,4,2],read_set=sorted(read),key=key,words=words,ciphertext=rows),
        actual=dict(names=names,first=first,second=second,conditional_equal_heads_raw_position=1,all_cells_loaded=1036),
        native_fit=False,seconds=time.monotonic()-start,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in[corpus,HERE/'PLAN.md',HERE/'THEOREM.md',HERE/'run.py']})
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n');print({k:v for k,v in result.items()if k not in ['cases','hashes']})


if __name__=='__main__':main()
