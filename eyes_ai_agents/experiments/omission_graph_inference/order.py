import hashlib,json,time
dump=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
sha=lambda b:hashlib.sha256(b).hexdigest()

def reconstruct(rows,texts,pairs,limit=1000000,seconds=30):
    n=len(pairs);before=[[0,0] for _ in pairs];after=[[0,0] for _ in pairs];allowed=[[True,True] for _ in pairs]
    for row,text in zip(rows,texts):
        for c in range(n):
            for o in (0,1):
                L,U=pairs[c][o],pairs[c][1-o]
                if c==row[0] and text[0]!=U:allowed[c][o]=False
        for prev,c,p in zip(row,row[1:],text[1:]):
            for o in (0,1):
                L,U=pairs[c][o],pairs[c][1-o]
                if p not in (L,U):allowed[c][o]=False
                elif L!=U:
                    if p==L:before[c][o]|=1<<prev
                    else:after[c][o]|=1<<prev
    started=time.monotonic();nodes=0;capped=False;path=[];values=[];answer=None;failed=set();allbits=(1<<n)-1
    def dfs(mask,last,firstL):
        nonlocal nodes,capped,answer
        nodes+=1
        if nodes>limit or (nodes%1024==0 and time.monotonic()-started>=seconds):capped=True;return False
        if mask==allbits:answer=dict(C=list(path),F=list(values),first_lower=firstL);return True
        state=(mask,last)
        if state in failed:return False
        for c in range(n):
            if mask>>c&1:continue
            for o in ((0,) if pairs[c][0]==pairs[c][1] else (0,1)):
                L,U=pairs[c][o],pairs[c][1-o]
                if not allowed[c][o] or before[c][o]&~mask or after[c][o]&mask:continue
                if last is not None and last!=L:continue
                path.append(c);values.append(U)
                if dfs(mask|1<<c,U,L if last is None else firstL):return True
                path.pop();values.pop()
                if capped:return False
        failed.add(state);return False
    dfs(0,None,None)
    if answer is not None:answer['key_sha256']=sha(dump([answer['C'],answer['F'],answer['first_lower']]))
    return dict(status='SAT' if answer is not None else ('UNKNOWN_LIMIT' if capped else 'UNSAT_LEARNED_MAP_AND_TEXT'),nodes=nodes,seconds=time.monotonic()-started,witness=answer)

def physical(rows,C,F):
    out=[]
    for row in rows:
        prev=None;plain=[]
        for c in row:
            available=C if prev is None else [a for a in C if a!=prev]
            plain.append(F[available.index(c)]);prev=c
        out.append(plain)
    return out
