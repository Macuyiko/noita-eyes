from delay_fit import *
from pysat.solvers import Cadical195
from pysat.card import CardEnc
from pysat.formula import IDPool
F=Path(__file__)
def fit(src,d):
 A,H,cut,dom,edges,pos=domains(src)
 H=[i for i in range(83) if H[i]]
 M=Cadical195();pool=IDPool()
 def atmost(v):
    if len(v)>1:M.append_formula(CardEnc.atmost(v,1,vpool=pool).clauses)
 def exactly(v):
    M.add_clause(v);atmost(v)
 slots=[]
 for k,r in enumerate(dom):
    line=[]
    for i in range(83):
        if k and pos(i,edges[k-1][2])in H:
            row=slots[edges[k-1][0]][i]
            for c,b in row.items():
                if i not in r[c]:M.add_clause([-b])
        else:
            row={c:pool.id()for c in range(83) if i in r[c]}
            exactly(list(row.values()))
        line.append(row)
    for c in range(83):exactly([s[c]for s in line if c in s])
    slots.append(line)
 routes={}
 for k,w in enumerate(names):
    curs=0
    for t in range(1,len(d[w])):
        after=curs
        if k>0 and t==events[k][1]:after=k
        elif k in (7,8)and t==3:after=1
        elif t==cut[k]:after=k+9
        routes[w,t]=(curs,after)
        curs=after
 def read(w,t):
    k=routes[w,t][0];c=d[w][t]
    return {pos(i,t):row[c]for i,row in enumerate(slots[k])if c in row}
 print('SAT',pool.top,M.nof_clauses(),flush=True)
 M.conf_budget(300000)
 st=M.solve_limited();print(st,M.accum_stats(),flush=True)
 if not st:return
 primary={}
 for (w,t),(k,j)in routes.items():
    if j!=k:primary[j]=(w,t)
 def evalkey():
    trues=set(M.get_model());decks=[]
    for line in slots:decks.append([next(c for c,b in row.items()if b in trues)for row in line])
    return decks
 def code(decks,w,t):
    k=routes[w,t][0]
    return pos(decks[k].index(d[w][t]),t)
 for trial in range(100):
    decks=evalkey()
    special={};bad=[]
    for (w,t),(k,j)in routes.items():
        if t==1:continue
        p=code(decks,w,t-1),code(decks,w,t)
        if p in special and special[p][2]!= (j if j!=k else 0):
            bad.append((p,w,t,*special[p][:2]))
        if p not in special or k!=j:special[p]=(w,t,j if j!=k else 0)
    if not bad:break
    for (a,b),w,t,v,u in bad:
        M.add_clause([-read(w,t-1)[a],-read(w,t)[b],-read(v,u-1)[a],-read(v,u)[b]])
    M.conf_budget(300000)
    if not M.solve_limited():return
 else:return
 def at(k,t):return [pos(decks[k].index(c),t)for c in range(83)]
 init=at(0,1);actions={}
 for j,(k,_,v)in enumerate(edges,1):
    if v==146:continue
    before=at(k,v-1);after=at(j,v)
    w,t=primary[j];a,b=code(decks,w,t-1),code(decks,w,t)
    actions[f'{a},{b}']=[after[before.index(i)]for i in range(83)]
 print('solved',trial,len(actions))
 return dict(deck=[init.index(i)for i in range(83)],ordinary=A,actions=actions,readable=H)
if __name__=='__main__':
    key=fit('tmp/delay_reduce.txt',D)
    if key:Path('tmp/delay_candidate.json').write_text(json.dumps(key))
