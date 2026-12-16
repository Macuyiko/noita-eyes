import hashlib,json,random
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
WINDOWS=[('E2',39,'E2',74,32),('E4',57,'E5',58,33),('E4',68,'W4',71,34)]

def equations(rows,d):
    names=list(rows);out=[]
    for na,a,nb,b,length in WINDOWS:
        for j in range(length):
            row=[0]*(83+d+9)
            for i,v in [(rows[nb][b+j],1),(rows[na][a+j],-1),(83+(b+j)%d,-1),(83+(a+j)%d,1),
                        (83+d+names.index(nb),-1),(83+d+names.index(na),1)]:row[i]=(row[i]+v)%83
            out.append(row)
    return out

def gate(rows,d,certificate=True):
    eq=equations(rows,d);basis={}
    for i,original in enumerate(eq):
        row=original[:];weights={i:1}
        for pivot,(old,proof) in sorted(basis.items()):
            f=row[pivot]
            if f:
                row=[(x-f*y)%83 for x,y in zip(row,old)]
                for j,c in proof.items():weights[j]=(weights.get(j,0)-f*c)%83
        pivot=next((i for i,v in enumerate(row) if v),None)
        if pivot is not None:
            inv=pow(row[pivot],-1,83)
            basis[pivot]=([v*inv%83 for v in row],{j:c*inv%83 for j,c in weights.items() if c})
    residuals={}
    for label in range(83):
        row=[0]*len(eq[0]);row[label]=1;proof={}
        for pivot,(old,weights) in sorted(basis.items()):
            f=row[pivot]
            if f:
                row=[(x-f*y)%83 for x,y in zip(row,old)]
                for j,c in weights.items():proof[j]=(proof.get(j,0)+f*c)%83
        signature=tuple(row)
        if signature in residuals:
            a,prior=residuals[signature]
            terms={j:(prior.get(j,0)-proof.get(j,0))%83 for j in set(prior)|set(proof)}
            result=dict(status='FORCED_Q_COLLISION',labels=[a,label],rank=len(basis))
            if certificate:result['terms']=[[j,c] for j,c in sorted(terms.items()) if c]
            return result
        residuals[signature]=(label,proof)
    return dict(status='UNKNOWN_NO_FORCED_COLLISION',rank=len(basis))

def plants(rows):
    names=list(rows);parent={(n,t):(n,t) for n,row in rows.items() for t in range(len(row))}
    def root(c):
        while parent[c]!=c:c=parent[c]
        return c
    for na,a,nb,b,length in WINDOWS:
        for j in range(length):parent[root((na,a+j))]=root((nb,b+j))
    result=[]
    for d in (2,7,14,16):
        for size in (37,63):
            rng=random.Random(281000+d*100+size)
            q=list(range(83));rng.shuffle(q);inv=[q.index(v) for v in range(83)]
            key=[rng.randrange(83) for _ in range(d)];offsets={n:rng.randrange(83) for n in names}
            values=rng.sample(range(83),size);components={}
            plaintext={};encoded={}
            for n,row in rows.items():
                plaintext[n]=[];encoded[n]=[]
                for t in range(len(row)):
                    r=root((n,t))
                    if r not in components:components[r]=rng.choice(values)
                    p=components[r];plaintext[n].append(p)
                    encoded[n].append(inv[(p+key[t%d]+offsets[n])%83])
            checks=[gate(encoded,period,False) for period in range(1,17)]
            assert checks[d-1]['status']=='UNKNOWN_NO_FORCED_COLLISION'
            fullkey=dict(q=q,key=key,offsets=offsets)
            result.append(dict(d=d,input_support_size=size,key=fullkey,key_sha256=sha(dump(fullkey)),
                               input_sha256=sha(dump(plaintext)),plaintext=plaintext,rows=encoded,checks=checks))
    return result

def main():
    raw=(ROOT/'data/corpus.json').read_bytes()
    assert sha(raw)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    rows=json.loads(raw)['full'];assert sum(map(len,rows.values()))==1036
    controls=plants(rows)
    actual=[dict(d=d,**gate(rows,d)) for d in range(1,17)]
    result=dict(corpus_sha256=sha(raw),code_sha256=sha(Path(__file__).read_bytes()),plan_sha256=sha((P/'PLAN.md').read_bytes()),
                windows=WINDOWS,controls=controls,actual=actual,
                interpretation='Only conditional model plus three full-cell plaintext equality premises. No identified plaintext, language, alphabet, key or broader periodic-family exclusion.')
    (P/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps([{k:v for k,v in a.items() if k!='terms'} for a in actual],indent=2))

if __name__=='__main__':main()
