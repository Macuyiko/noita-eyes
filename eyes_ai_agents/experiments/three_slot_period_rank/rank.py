"""Independent bounded-rank equality-partition SAT check on all period obligations."""
import itertools
import json
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from pysat.solvers import Solver
from run import HERE, ROOT, obligations

def main():
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    n=35
    edges=obligations(rows['E2'][41:106],n)
    ids=IDPool()
    def eq(i,j): return ids.id((min(i,j),max(i,j)))
    base=[[eq(a,b) for a,b in group] for group in edges]
    for a,b,c in itertools.combinations(range(n),3):
        x,y,z=eq(a,b),eq(b,c),eq(a,c)
        base.extend(([-x,-y,z],[-y,-z,x],[-z,-x,y]))
    reps=[ids.id(('repeat',i)) for i in range(n)]
    for j in range(n):
        for i in range(j): base.append([-eq(i,j),reps[j]])
    answer={}
    for cap in range(5,11):
        capcnf=CardEnc.atmost(reps,cap,vpool=ids,encoding=EncType.seqcounter)
        with Solver(name='cadical195',bootstrap_with=base+capcnf.clauses) as s:
            sat=s.solve()
            answer[cap]=sat
            if sat:
                pos=set(x for x in s.get_model() if x>0)
                word=[min([i for i in range(j) if eq(i,j) in pos]+[j]) for j in range(n)]
                assert all(any(word[a]==word[b] for a,b in group) for group in edges)
                assert n-len(set(word))<=cap
                answer['word']=word
                break
    (HERE/'rank.json').write_text(json.dumps(answer,indent=2))
    print(answer)
if __name__=='__main__': main()
