from phrase_fold import *
import sys
from pysat.solvers import Cadical195
from pysat.card import CardEnc
from pysat.formula import IDPool
Q=Path(__file__)
def pins(w,e):
    z=D["E1"]
    pairs={'N':(z[34:59],z[62:87]),'I':(w[29:50],z[29:50]),'J':(w[61:80],z[59:78]),'L':(w[91:],z[87:]),'A':(w[51:57],z[51:57]),'B':(w[81:87],z[79:85])}
    return pairs|{'U':(w[25:29],w[57:61]),'V':(e[25:34],e[62:71]),'G':(w[29:57],e[34:62]),'H':(w[61:87],e[71:97]),'S':(w[34:61],w[64:91]),'T':(e[39:71],e[74:106]),'K':(w[91:],e[106:])}
def check(M,w,e):
    for k,(a,b) in pins(w,e).items():
        assert sorted(M[k])==list(range(83)) and [M[k][c] for c in a]==b
    for i in range(83):
        for a,b,c,d in [('G','U','V',None),('H','U','V','G'),('H','S','T','G'),('K','S','T','H'),('N','I','J','S'),('N','J','L','S'),('N','A','B','S')]:
            assert M[a][M[b][i]]==M[c][M[d][i] if d else i]
def equiv(s,x,y,g):s.add_clause([-g,-x,y]);s.add_clause([-g,x,-y])
def solve(w,e):
    p=IDPool();s=Cadical195();n=83
    M={k:[[p.id() for j in range(n)] for i in range(n)]for k in pins(w,e)}
    V={k:[[p.id() for j in range(7)] for i in range(n)]for k in M}
    for k,(a,b) in pins(w,e).items():
        for v in M[k]+list(zip(*M[k])):
            s.add_clause(list(v));s.append_formula(CardEnc.atmost(list(v),1,vpool=p).clauses)
        for x,y in zip(a,b):s.add_clause([M[k][x][y]])
        for i,row in enumerate(M[k]):
            for j,g in enumerate(row):
                for bit,x in enumerate(V[k][i]):s.add_clause([-g,x if j>>bit&1 else -x])
    for i in range(n):
        for a,b,c,d in [('G','U','V',None),('H','U','V','G'),('H','S','T','G'),('K','S','T','H'),('N','I','J','S'),('N','J','L','S'),('N','A','B','S')]:
            z=V[c][i] if not d else [p.id() for _ in range(7)]
            for j in range(n):
                for x,y in zip(z,V[a][j]):equiv(s,x,y,M[b][i][j])
                if d:
                    for x,y in zip(z,V[c][j]):equiv(s,x,y,M[d][i][j])
    print(s.nof_clauses(),flush=True)
    s.conf_budget(450000);ans=s.solve_limited();print(ans,s.accum_stats(),flush=True)
    if ans:
        model=set(s.get_model())
        res={k:[next(i for i,v in enumerate(row)if v in model) for row in rows]for k,rows in M.items()}
        check(res,w,e);return res
if __name__=='__main__':
    r=solve(D['W1'],D['E2'])
    Q.with_suffix('.json').write_text(json.dumps(dict(hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in [Q,P,C]},coordinates='raw W1 E2 E1 body start 1 to end',maps=r))+'\n')
