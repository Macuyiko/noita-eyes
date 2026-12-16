from phrase_fast import *
T=Path(__file__);F=Q.with_suffix('.json')
def expand(S,w,z):
    pairs={'N':(z[34:59],z[62:87]),'I':(w[29:50],z[29:50]),'J':(w[61:80],z[59:78]),'L':(w[91:],z[87:]),'A':(w[51:57],z[51:57]),'B':(w[81:87],z[79:85])}
    s=Cadical195();n=83;p=IDPool()
    M={k:[[p.id() for j in range(n)] for i in range(n)]for k in pairs}
    V={k:[[p.id() for j in range(7)] for i in range(n)]for k in pairs}
    for k,(a,b) in pairs.items():
        for v in M[k]+list(zip(*M[k])):
            s.add_clause(list(v));s.append_formula(CardEnc.atmost(list(v),1,vpool=p).clauses)
        for x,y in zip(a,b):s.add_clause([M[k][x][y]])
        for i,row in enumerate(M[k]):
            for j,g in enumerate(row):
                for bit,x in enumerate(V[k][i]):s.add_clause([-g,x if j>>bit&1 else -x])
    for a,b in ['IJ','JL','AB']:
        for i in range(n):
            for j in range(n):
                for x,y in zip(V[b][S[i]],V['N'][j]):equiv(s,x,y,M[a][i][j])
    s.conf_budget(180000);ans=s.solve_limited();print(ans,s.accum_stats(),flush=True)
    if ans:
        model=set(s.get_model())
        res={k:[next(i for i,v in enumerate(row)if v in model) for row in rows]for k,rows in M.items()}
        for a,b in ['IJ','JL','AB']:
            assert all(res[b][S[i]]==res['N'][res[a][i]] for i in range(n))
        return res
if __name__=='__main__':
    m=json.loads(F.read_bytes())['maps'];r=expand(m['S'],D['W1'],D['E1'])
    T.with_suffix('.json').write_text(json.dumps(dict(hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest()for f in [T,F,Q,P,C]},coordinates='raw W1 E1 from 1 to end',maps=r))+'\n')
