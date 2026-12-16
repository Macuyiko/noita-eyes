from phrase_fold import *
from ortools.sat.python import cp_model
Q=Path(__file__)
def pins(w,e):
    return {'U':(w[25:29],w[57:61]),'V':(e[25:34],e[62:71]),'G':(w[29:57],e[34:62]),'H':(w[61:87],e[71:97]),'S':(w[34:61],w[64:91]),'T':(e[39:71],e[74:106]),'K':(w[91:],e[106:])}
def check(M,w,e):
    for k,(a,b) in pins(w,e).items():
        assert sorted(M[k])==list(range(83)) and [M[k][c] for c in a]==b
    for i in range(83):
        for a,b,c,d in [('G','U','V',None),('H','U','V','G'),('H','S','T','G'),('K','S','T','H')]:
            assert M[a][M[b][i]]==M[c][M[d][i] if d else i]
def solve(w,e):
    m=cp_model.CpModel()
    M={k:[m.new_int_var(0,82,f'{k}{i}') for i in range(83)] for k in 'UVGHSTK'}
    for k,(a,b) in pins(w,e).items():
        m.add_all_different(M[k])
        for x,y in zip(a,b):m.add(M[k][x]==y)
    for i in range(83):
        m.add_element(M['U'][i],M['G'],M['V'][i])
        for a,b,c,d in ['HUVG','HSTG','KSTH']:
            t=m.new_int_var(0,82,'')
            m.add_element(M[b][i],M[a],t);m.add_element(M[d][i],M[c],t)
    s=cp_model.CpSolver();s.parameters.num_search_workers=8;s.parameters.max_time_in_seconds=55
    st=s.solve(m);print(s.status_name(st),s.num_branches,s.wall_time,flush=True)
    if st in [cp_model.FEASIBLE,cp_model.OPTIMAL]:
        res={k:[s.value(v) for v in seq]for k,seq in M.items()};check(res,w,e);return res
if __name__=='__main__':
    r=solve(D['W1'],D['E2'])
    Q.with_suffix('.json').write_text(json.dumps(dict(hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in [Q,P,C]},coordinates='raw W1 E2 body start 1 to end',maps=r))+'\n')
