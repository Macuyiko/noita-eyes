"""Independent key/oracle checks; imports only N189's independent schema copy."""
import hashlib,itertools,json
from independent_schema import Schema,generate,values,tokens,valid_key
from independent_native import constraints,holds
pack=lambda x:json.dumps(x,separators=(',',':')).encode()
digest=lambda x:hashlib.sha256(pack(x)).hexdigest()

def replay(rows,n,cap,u,G,A):
    valid_key(u,G,A);assert len(A)<=cap;labels=sorted(set(range(n))-{u});lookup={x:j for j,x in enumerate(labels)};R=[lookup[G[x]] for x in labels];count=0
    for raw in rows:
        D=[u]+labels;h=D.index(raw[0]);D[0],D[h]=D[h],D[0];output=[raw[0]]
        for t,x in enumerate(tokens(raw,u,n)):
            y=x
            for _ in range(t):y=G[y]
            assert y in A;p=1+lookup[y];output.append(D[p]);D[0],D[p]=D[p],D[0];old=D[1:]
            for j,k in enumerate(R):D[1+k]=old[j]
            count+=1
        assert output==raw
    return count

def oracle(rows,n,cap):
    for u in range(n):
        labels=sorted(set(range(n))-{u});observed=[tokens(row,u,n) for row in rows]
        for perm in itertools.permutations(labels):
            G=list(range(n))
            for x,y in zip(labels,perm):G[x]=y
            required=set()
            for row in observed:
                for t,x in enumerate(row):
                    for _ in range(t):x=G[x]
                    required.add(x)
            # Any superset support <=cap works; testing the minimum union covers ALL A.
            if len(required)<=cap:return True
    return False

def cnf_check(job,key):
    n=job['n'];rows=job['rows'];S=Schema(n,max(map(len,rows))-2,job['cap']);obs=[(u,t,x) for u in range(n) for row in rows for t,x in enumerate(tokens(row,u,n))];v=values(S,key['u'],key['G'],key['A']);h=hashlib.sha256();count=cards=0
    for frame in constraints(S,obs):assert holds(v,frame);h.update(pack(frame)+b'\n');count+=frame[0]=='clause';cards+=frame[0]=='atmost'
    body=replay(rows,n,job['cap'],key['u'],key['G'],key['A'])
    return {'variables':S.base,'clauses':count,'atmost_constraints':cards,'formula_sha256':h.hexdigest(),'observations_sha256':digest(obs),'replayed_body_cells':body,'normalized_key_sha256':digest([key['u'],key['G'],key['A']])}

def boolean_oracle(C):
    return any(all(any(bits[abs(x)-1]==(x>0) for x in row) for row in C) for bits in itertools.product((False,True),repeat=6))
