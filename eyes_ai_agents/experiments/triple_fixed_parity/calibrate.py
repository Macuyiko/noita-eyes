"""Independent parity and physical two-move checks, without a SAT solver."""
import itertools
def sign(p):return sum(p[a]>p[b] for a in range(len(p)) for b in range(a+1,len(p)))%2
def run():
    modes={0:[],1:[]}
    for t in itertools.combinations(range(9),3):
        if t in ((0,1,2),(0,1,3),(0,3,4),(3,4,5)):continue
        order=t+tuple(c for c in range(9) if c not in t)
        assert sign(order)==(sum(t)-3)%2;modes[sign(order)].append(t)
    counts={}
    for mode,commands in modes.items():
        tested=0
        for a,b in itertools.product(commands,repeat=2):
            head=list(range(9));blank=frozenset(head[:3]);board={frozenset(t):i for i,t in enumerate(itertools.combinations(range(9),3))};board[blank]=-1;out=[]
            for t in (a,b):
                new=frozenset(head[i] for i in t);out.append(board[new]);board[blank],board[new]=board[new],board[blank]
                head=[head[i] for i in t]+[head[i] for i in range(9) if i not in t];blank=new
            assert out[0]>=0 and out[1]>=0 and out[0]!=out[1];tested+=1
        counts[str(mode)]=dict(commands=len(commands),no_double_pairs=tested)
    # Exact truth assignment for the XOR recurrence, all four-card permutations.
    clauses=[[-1,-2,-3],[1,2,-3],[1,-2,3],[-1,2,3]]
    for bits in itertools.product((False,True),repeat=3):
        val=(False,)+bits;assert all(any(val[abs(l)]==(l>0) for l in c) for c in clauses)==(bits[2]==(bits[0]^bits[1]))
    for p in itertools.permutations(range(4)):
        inv=[p[a]>p[b] for a,b in itertools.combinations(range(4),2)]
        state=False
        for bit in inv:state^=bit
        assert int(state)==sign(p)
    assert counts['0']['commands']==42 and counts['1']['commands']==38
    return dict(modes=counts,permutations4=24,xor_truth_cases=8)
