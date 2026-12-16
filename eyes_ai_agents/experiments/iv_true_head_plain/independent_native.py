"""Primary table construction independent of native worker/encoder."""
def constraints(S,obs):
    for groups in (S.p,list(map(list,zip(*S.p)))):
        for row in groups:yield ['clause',list(row)];yield ['atmost',list(row),1]
    yield ['clause',S.z[:]];yield ['atmost',S.z[:],1]
    for u,z in enumerate(S.z):yield ['clause',[-z,S.p[u][u]]];yield ['clause',[-z,-S.m[0][u]]]
    for before,after in zip(S.m,S.m[1:]):
        for x,row in enumerate(S.p):
            for y,p in enumerate(row):yield ['clause',[-p,-after[x],before[y]]];yield ['clause',[-p,after[x],-before[y]]]
    for row in S.m:yield ['atmost',row[:],S.cap]
    for u,t,x in obs:yield ['clause',[-S.z[u],S.m[t][x]]]

def holds(v,frame):
    truth=[v[abs(lit)]==(lit>0) for lit in frame[1]]
    return any(truth) if frame[0]=='clause' else sum(truth)<=frame[2]
