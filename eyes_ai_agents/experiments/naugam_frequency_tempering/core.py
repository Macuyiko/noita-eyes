import ctypes,hashlib,json,math
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def save(name,x):(HERE/name).write_text(json.dumps(x,indent=2)+'\n')
def costs(config):
    W=config['rank_weights'];return[round(config['quantum']*(-math.log2(w/sum(W))/config['outside_bits']))for w in W]
def literal(rows,key,param,C):
    n,d,s,k=param;bad=0;counts=[0]*k;words=[]
    for row in rows:
        board=key[:];word=[]
        for t,c in enumerate(row):
            h=board.index(c);word.append(h)
            if t:
                if h>=k:bad+=1
                else:counts[h]+=1
            j=(h+d)%n;board[h],board[j]=board[j],board[h];board=board[-s:]+board[:-s]if s else board
        words.append(word)
    return dict(fitness=4096*bad+sum(a*b for a,b in zip(sorted(counts,reverse=True),C)),bad=bad,heads=words,inside_counts=counts)
def encrypt(words,key,param):
    n,d,s,k=param;rows=[]
    for word in words:
        board=key[:];row=[]
        for t,h in enumerate(word):
            assert h<(n if t==0 else k);row.append(board[h]);j=(h+d)%n;board[h],board[j]=board[j],board[h];board=board[-s:]+board[:-s]if s else board
        rows.append(row)
    return rows
def library():
    dll=ctypes.CDLL(str(HERE/'profile.dll'));I=ctypes.POINTER(ctypes.c_int);U=ctypes.POINTER(ctypes.c_uint64)
    dll.profile.argtypes=[ctypes.c_int]*5+[I,I,I,I,I];dll.profile.restype=ctypes.c_int
    dll.batch.argtypes=[ctypes.c_int]*5+[I,I,I,I,ctypes.c_double,U,ctypes.c_int,I,I,I,U];dll.batch.restype=ctypes.c_int
    return dll
def arrays(rows,key,C):
    ints=lambda a:(ctypes.c_int*len(a))(*a)
    return ints(list(map(len,rows))),ints([c for row in rows for c in row]),ints(C),ints(key)
def score(rows,key,param,C):
    L,text,cost,root=arrays(rows,key,C);bad=ctypes.c_int();E=library().profile(*param,len(rows),L,text,cost,root,ctypes.byref(bad));return E,bad.value
def native_batch(request):
    rows,param,C,key,T,seed,attempts=request;n=param[0];L,text,cost,root=arrays(rows,key,C);best=(ctypes.c_int*n)();valid=(ctypes.c_int*n)();out=(ctypes.c_int*5)();rng=ctypes.c_uint64(seed);stats=(ctypes.c_uint64*5)()
    E=library().batch(*param,len(rows),L,text,cost,root,T,ctypes.byref(rng),attempts,best,valid,out,stats)
    return dict(key=list(root),fitness=E,bad=out[0],best_key=list(best),best_fitness=out[1],best_bad=out[2],valid_key=list(valid)if out[3]else None,
                valid_fitness=out[4]if out[3]else None,rng=rng.value,stats=list(stats))
