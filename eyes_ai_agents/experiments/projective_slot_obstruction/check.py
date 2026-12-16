"""Independent physical-board, point-permutation and cycle-lemma audit."""
import hashlib,itertools,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def physical(rows):
    out={}
    for n,row in rows.items():
        board=[-1]+list(range(83));trace=[]
        for c in row:
            old=board.index(-1);new=board.index(c);trace.append([old,new])
            board[old],board[new]=board[new],board[old]
        out[n]=trace
    return out
def mp(matrix,x,p=83):
    a,b,c,d=matrix
    n,z=(a,c) if x==p else ((a*x+b)%p,(c*x+d)%p)
    if z%p==0:return p
    return n*next(k for k in range(1,p) if k*z%p==1)%p
def matrices(p):
    for b,c,d in itertools.product(range(p),repeat=3):
        if (d-b*c)%p:yield 1,b,c,d
    for c in range(1,p):
        for d in range(p):yield 0,1,c,d
def extract(trace,s,e,t):
    m={}
    for k in range(e-s):
        for old,new in zip(trace['E4'][s+k],trace['W4'][t+k]):
            assert m.get(old,new)==new;m[old]=new
    assert len(m)==len(set(m.values()));return m

def main():
    result=json.loads((HERE/'result.json').read_bytes())
    for p,h in result['hashes'].items():assert sha(ROOT/p)==h
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    trace=physical(rows)
    for name,s,e,t in [('full',68,102,71),('trimmed',69,102,72)]:
        rec=result['actual'][name];m=extract(trace,s,e,t)
        assert m=={int(k):v for k,v in rec['mapping'].items()}
        for edge in rec['certificate']:
            x,y=edge['edge'];assert m[x]==y
            occurrences=[[i,t+i-s,j] for i in range(s,e) for j in range(2)
                         if trace['E4'][i][j]==x and trace['W4'][t+i-s][j]==y]
            assert occurrences==edge['occurrences'] and occurrences
        assert m[35]==44 and m[44]==35 and m[57]==58 and m[58]==37 and 37!=57
    # Independently check supplied full-shape sources by explicit position arrays.
    for src in json.loads((HERE/'sources.json').read_bytes()):
        chart=src['chart'];assert sorted(chart)==list(range(84)) and chart[0]==83
        histories={}
        for n,commands in src['commands'].items():
            frame=[mp(src['reset'][n],x) for x in range(84)]
            board=[None]*84
            for token,pos in enumerate(chart):board[pos]=token-1
            out=[];histories[n]=[]
            for p in commands:
                histories[n].append(frame[:]);old,new=frame[83],frame[p]
                assert 0<p<83 and board[old]==-1 and board[new]>=0
                out.append(board[new]);board[old],board[new]=board[new],board[old]
                frame=[frame[mp((p,-1,1,0),x)] for x in range(84)]
            assert out==src['full'][n]
        assert src['commands']['E4'][68:102]==src['commands']['W4'][71:105]
        tr=physical(src['full'])
        for name,s,e,t in [('full',68,102,71),('trimmed',69,102,72)]:
            m=extract(tr,s,e,t);rec=src['records'][name]
            assert m=={int(k):v for k,v in rec['mapping'].items()}
            f1,f2=histories['E4'][s],histories['W4'][t]
            perm=[f2[f1.index(x)] for x in range(84)]
            assert perm==[mp(rec['motion'],x) for x in range(84)]
            assert all(perm[chart[x]]==chart[y] for x,y in m.items())
    inventory=[]
    for p in (2,3,5,7,11):
        count=swapping=0
        for matrix in matrices(p):
            perm=[mp(matrix,x,p) for x in range(p+1)];assert sorted(perm)==list(range(p+1))
            if any(perm[x]!=x and perm[perm[x]]==x for x in range(p+1)):
                assert all(perm[perm[x]]==x for x in range(p+1));swapping+=1
            count+=1
        assert count==p*(p*p-1);inventory.append(dict(p=p,actions=count,with_two_cycle=swapping))
    # After conjugating a swapped pair to (infinity,0), the matrix must
    # be [[0,b],[c,0]], bc nonzero. Normalize b=1: 82 possibilities over F83.
    for c in range(1,83):
        perm=[mp((0,1,c,0),x) for x in range(84)]
        assert perm[0]==83 and perm[83]==0 and all(perm[perm[x]]==x for x in range(84))
    outside=list(range(84));outside[35],outside[44]=44,35
    outside[57],outside[58],outside[37]=58,37,57
    assert all(outside[x]==y for x,y in [(35,44),(44,35),(57,58),(58,37)])
    assert outside[outside[57]]!=57
    audit=dict(passed=True,exact_raw_certificate=True,source_cells=2072,finite_field_inventory=inventory,
               normalized83_swaps=82,outside_projective_counterexample=outside,
               hashes={p:sha(HERE/p) for p in ['PLAN.md','run.py','check.py','sources.json','result.json']})
    (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n')
    print(json.dumps({k:v for k,v in audit.items() if k not in ('hashes','outside_projective_counterexample')},indent=2))
if __name__=='__main__':main()
