"""Necessary global return-time constraints for a fixed boundary head and landing."""
from concurrent.futures import ProcessPoolExecutor
from collections import Counter
from itertools import combinations
from pathlib import Path
import hashlib,json
from pysat.card import CardEnc,EncType
from pysat.solvers import Solver
from r3_visible_boundary import Clock,ROOT,HERE

def gapvar(d):return 84+d%83


def initial(rows):
    cls=set()
    for row in rows:
        previous={}
        for j,c in enumerate(row):
            if c in previous:
                i=previous[c]
                cls.add(tuple([-c-1,gapvar(j-i)]+sorted({v+1 for v in row[i+1:j]})))
            previous[c]=j
    return list(map(list,cls))


def conflict(rows,mask,r):
    # Same boundary history implies equal frames. At a fixed boundary head,
    # the next marker identity determines its offset, and conversely.
    by_label={};by_offset={}
    for row in rows:
        history=();last=-1;prev=None
        for i,c in enumerate(row):
            if c not in mask:continue
            guards={-c-1}|{x+1 for x in row[:i] if x not in mask}|{-x-1 for x in row[:i] if x in mask}
            delay=i-last
            if prev is not None and ((prev==c)!=(delay%83==r)):
                inner={x+1 for x in row[last+1:i]}
                cond=gapvar(delay) if prev==c else -gapvar(delay)
                return list(inner|{-prev-1,-c-1,cond})
            for dic,k,v in [(by_label,(history,c),delay%83),(by_offset,(history,delay%83),c)]:
                if k in dic and dic[k][0]!=v:return list(dic[k][1]|guards)
                dic[k]=(v,guards)
            history=history+(i,)
            prev,last=c,i
    return None


def enumerate_four(clock,rows):
    cls=[[c+1 for c in v] for v in clock.intervals(rows)]
    cls+=CardEnc.atmost(list(range(1,84)),bound=4,encoding=EncType.seqcounter).clauses
    out=[]
    with Solver(name='cadical195',bootstrap_with=cls) as sat:
        while sat.solve():
            m=[v-1 for v in sat.get_model() if 1<=v<=83]
            reject=clock.validate(rows,m)
            if reject is None:out.append(m)
            sat.add_clause(reject if reject is not None else [-v-1 for v in m])
    return out


def run_case(job):
    k,s,rows=job
    clock=Clock(k,s)
    cls=[[c+1 for c in v] for v in clock.intervals(rows)]+initial(rows)
    allowed_q=[q for q in range(k) if all((h-s)%83>=k for h in range(k) if h!=q)]
    allowed=[gapvar(d) for d in range(83) if any((q+(d-1)*s)%83>=k for q in allowed_q)]
    cls.append(allowed)
    cls.extend([[-gapvar(d)] for d in range(83) if gapvar(d) not in allowed])
    cls.extend([[-a,-b] for a,b in combinations(allowed,2)])
    res={}
    for size in range(1,22):
        card=CardEnc.atmost(list(range(1,84)),bound=size,top_id=166,encoding=EncType.seqcounter)
        with Solver(name='cadical195',bootstrap_with=cls+card.clauses) as sat:
            while sat.solve():
                sol=sat.get_model()
                m={x-1 for x in sol if 1<=x<=83}
                r=next(x-84 for x in sol if 84<=x<=166)
                reject=conflict(rows,m,r) or clock.validate(rows,m)
                if reject is None:
                    assert len(m)==size
                    res=dict(minimum=size,mask=sorted(m),residue=r,
                             events=sum(c in m for row in rows for c in row))
                    break
                sat.add_clause(reject);cls.append(reject)
            if res:break
    if not res:res=dict(lower=22)
    return dict(k=k,s=s,**res)


def main():
    src=ROOT/'data/corpus.json'
    raw=json.loads(src.read_bytes())['full'];rows=list(raw.values())
    assert sum(map(len,rows))==1036
    four={s:enumerate_four(Clock(37,s),rows) for s in (37,38,39)}
    with ProcessPoolExecutor(max_workers=10) as pool:
        results=list(pool.map(run_case,[(k,s,rows) for k in (27,37) for s in range(k-1,42)]))
    print([(r['k'],r['s'],r.get('minimum'),r.get('events')) for r in results],flush=True)
    out=dict(results=results,four=four,coords='raw0 header included, all nine exposed; reflected strides equivalent',
         hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,Path(__file__),HERE/'r3_visible_boundary.py')})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))

if __name__=='__main__':main()
