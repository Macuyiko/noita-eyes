"""Exact binary linear-system enumeration and necessary repeated-slot bound."""
from fractions import Fraction
import itertools

def binary(problem,max_free=16):
    cols=len(problem['components']);a=[[Fraction(x) for x in e['coefficients']+[e['rhs']]] for e in problem['equations']]
    pivots=[];row=0
    for col in range(cols):
        p=next((i for i in range(row,len(a)) if a[i][col]),None)
        if p is None:continue
        a[row],a[p]=a[p],a[row];scale=a[row][col];a[row]=[x/scale for x in a[row]]
        for i in range(len(a)):
            if i==row or not a[i][col]:continue
            scale=a[i][col];a[i]=[x-scale*y for x,y in zip(a[i],a[row])]
        pivots.append(col);row+=1
    if any(not any(r[:-1]) and r[-1] for r in a):return dict(status='INCONSISTENT',solutions=[],free=[],tested=0)
    free=[j for j in range(cols) if j not in pivots]
    if len(free)>max_free:return dict(status='UNKNOWN_DIMENSION',free=free,solutions=None,tested=0)
    solutions=[];tested=0
    for bits in itertools.product([0,1],repeat=len(free)):
        tested+=1;x=[Fraction(0)]*cols
        for j,b in zip(free,bits):x[j]=Fraction(b)
        for i,j in enumerate(pivots):x[j]=a[i][-1]-sum(a[i][f]*x[f] for f in free)
        if any(v not in (0,1) for v in x):continue
        result=list(map(int,x));assert all(sum(c*v for c,v in zip(e['coefficients'],result))==e['rhs'] for e in problem['equations'])
        solutions.append(result)
    return dict(status='COMPLETE',solutions=solutions,free=free,tested=tested)

def repeated_support(rows,n,H,left):
    banks=[set(left),set(range(n))-{H}-set(left)];witnesses=[{},{}]
    for i,row in enumerate(rows):
        owners={c:c for c in range(n) if c!=H};top=H;events=[];last={}
        for j,c in enumerate(row):
            if c==top:token=None
            else:token=owners.pop(c);owners[top]=token;top=c
            if token is not None:
                side=0 if token in banks[0] else 1
                if token in last:
                    middle=set(t for t in events[last[token]+1:] if t is not None)
                    rank=1+len(middle&banks[side]);witnesses[side].setdefault(str(rank),[i,j])
                last[token]=len(events)
            events.append(token)
    return dict(left_ranks=sorted(map(int,witnesses[0])),right_ranks=sorted(map(int,witnesses[1])),
                lower_bound=sum(len(w) for w in witnesses),rank_witnesses=witnesses)
