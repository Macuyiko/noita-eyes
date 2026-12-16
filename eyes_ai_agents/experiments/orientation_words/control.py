import collections,random

def repeated(rows):
    counter=collections.Counter(tuple(row[i:i+4]) for row in rows.values() for i in range(len(row)-3))
    return {word:n for word,n in counter.items() if n>1}

def atoms(row,protected):
    flags=[False]*(len(row)-1)
    for i in range(len(row)-3):
        if tuple(row[i:i+4]) in protected:flags[i:i+3]=[True]*3
    flags[:min(3,len(flags))]=[True]*min(3,len(flags));flags[max(0,len(flags)-3):]=[True]*min(3,len(flags));parts=[];i=0
    while i<len(flags):
        j=i+1
        if flags[i]:
            while j<len(flags) and flags[j]:j+=1
        parts.append((i,j));i=j
    return parts

def shuffle(row,start,protected,rng):
    parts=atoms(row,protected)
    if len(parts)<3:return row[:],dict(start=start,parts=parts,order=list(range(len(parts))))
    lifted=[2*c+((start+i)%2) for i,c in enumerate(row)];adj=collections.defaultdict(list)
    for k,(a,b) in enumerate(parts[1:-1],1):adj[lifted[a]].append(k)
    for values in adj.values():rng.shuffle(values)
    nodes=[lifted[parts[0][1]]];edges=[];result=[]
    while nodes:
        node=nodes[-1]
        if adj[node]:
            k=adj[node].pop();edges.append(k);nodes.append(lifted[parts[k][1]])
        else:
            nodes.pop()
            if edges:result.append(edges.pop())
    order=[0,*reversed(result),len(parts)-1];assert len(order)==len(parts) and sorted(order)==list(range(len(parts)))
    rebuilt=[lifted[0]]
    for k in order:
        a,b=parts[k];assert rebuilt[-1]==lifted[a];rebuilt.extend(lifted[a+1:b+1])
    assert len(rebuilt)==len(row) and all(v%2==(start+i)%2 for i,v in enumerate(rebuilt))
    return [v//2 for v in rebuilt],dict(start=start,parts=parts,order=order)

def invariants(before,after,start=0):
    assert len(before)==len(after) and before[:4]==after[:4] and before[-4:]==after[-4:]
    x=[2*c+((start+i)%2) for i,c in enumerate(before)];y=[2*c+((start+i)%2) for i,c in enumerate(after)]
    assert collections.Counter(x)==collections.Counter(y) and collections.Counter(zip(x,x[1:]))==collections.Counter(zip(y,y[1:]))
    assert collections.Counter(before)==collections.Counter(after) and collections.Counter(zip(before,before[1:]))==collections.Counter(zip(after,after[1:]))

def make(rows):
    protected=repeated(rows);rng=random.Random(370201);records=[]
    for attempt in range(1,33):
        out={};proof={}
        for name,row in rows.items():
            cut=2*len(row)//3;left,a=shuffle(row[:cut],0,protected,rng);right,b=shuffle(row[cut-1:],cut-1,protected,rng);out[name]=left+right[1:];proof[name]=[a,b]
            invariants(row[:cut],left);invariants(row[cut-1:],right,cut-1);invariants(row,out[name])
        changed=sum(a!=b for n,row in rows.items() for a,b in zip(row,out[n]));admitted=changed>=64 and repeated(out)==protected;records.append(dict(attempt=attempt,changed=changed,admitted=admitted))
        if admitted:return dict(status='ADMITTED',seed=370201,attempts=records,raw=out,proof=proof)
    return dict(status='UNKNOWN_CONTROL',seed=370201,attempts=records)
