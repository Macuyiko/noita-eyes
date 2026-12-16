import itertools
import bare_core
from bare_core import HERE,ROOT,sha,digest,write,verify_clauses,decode_model

def eligible(rows):
    pairs=[]
    for i,j in itertools.combinations(range(len(rows)),2):
        if rows[i][0]==rows[j][0]:continue
        headers={rows[i][0],rows[j][0]};end=1
        while end<min(len(rows[i]),len(rows[j]))and rows[i][end]==rows[j][end]and rows[i][end]not in headers:end+=1
        if end>1:pairs.append([i,j,end])
    return pairs

def build(rows,param):
    c,z=bare_core.build(rows,param);z.update(physical_variables=c.n,physical_clauses=len(c.clauses))
    pairs=eligible(rows);extent={}
    for i,j,end in pairs:
        for panel in [i,j]:extent[panel]=max(extent.get(panel,0),end-1)
    false=c.var()if pairs else None
    if false is not None:c.clause(-false)
    channels=[];hit={}
    for panel in sorted(extent):
        bits=[c.var()for _ in range(z['width'])];first=z['heads'][z['paths'][panel][0]];n,d,s,k=param;assert len(first)==n
        for h,H in enumerate(first):
            for proxy,root in zip(bits,z['root'][(h+d)%n]):c.clause(-H,-proxy,root);c.clause(-H,proxy,-root)
        tests=[];by_code={}
        for code in sorted(set(rows[panel][1:extent[panel]+1])):
            u=c.var();tests.append([code,u]);by_code[code]=u
            for b,v in enumerate(bits):c.clause(-u,v if code>>b&1 else-v)
            c.clause(u,*[-v if code>>b&1 else v for b,v in enumerate(bits)])
        flags=[];previous=false
        for t in range(1,extent[panel]+1):
            v=c.var();u=by_code[rows[panel][t]];c.clause(-previous,v);c.clause(-u,v);c.clause(previous,u,-v)
            flags.append(v);hit[panel,t]=v;previous=v
        channels.append(dict(panel=panel,bits=bits,tests=tests,hits=flags))
    for i,j,end in pairs:
        for t in range(1,end):
            a=hit[i,t];b=hit[j,t];pa=hit[i,t-1]if t>1 else false;pb=hit[j,t-1]if t>1 else false
            A=z['heads'][z['paths'][i][t]];B=z['heads'][z['paths'][j][t]]
            for x,y in zip(A,B):
                c.clause(a,b,-x,y);c.clause(a,b,x,-y)
                c.clause(pa,pb,-a,-x,-y);c.clause(pa,pb,-b,-x,-y)
    z.update(causal=dict(pairs=pairs,false=false,channels=channels),variables=c.n,clauses=len(c.clauses),causal_added_clauses=len(c.clauses)-z['physical_clauses'])
    return c,z

def values(z,key,words):
    before=bare_core.values(dict(z,variables=z['physical_variables']),key,words);out=bytearray(z['variables']+1);out[:len(before)]=before
    n,d,s,k=z['parameter']
    for channel in z['causal']['channels']:
        panel=channel['panel'];card=key[(words[panel][0]+d)%n]
        for b,v in enumerate(channel['bits']):out[v]=card>>b&1
        for code,v in channel['tests']:out[v]=card==code
        seen=False
        for t,v in enumerate(channel['hits'],1):seen=seen or z['rows'][panel][t]==card;out[v]=seen
    return out
