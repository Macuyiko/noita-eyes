import ctypes,hashlib,json,math,random
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
PARAM=[29,12,2,14];LENGTHS=[34,35,40,34,46,41,40,40,38]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def save(name,x):(HERE/name).write_text(json.dumps(x,indent=2)+'\n')
def physical(rows,key,param):
    n,d,s,k=param;words=[];bad=0
    for row in rows:
        board=key[:];word=[]
        for t,c in enumerate(row):
            h=board.index(c);word.append(h);bad+=t>0 and h>=k;j=(h+d)%n;board[h],board[j]=board[j],board[h];board=board[-s:]+board[:-s]if s else board
        words.append(word)
    return bad,words
def encrypt(words,key,param):
    n,d,s,k=param;rows=[]
    for word in words:
        board=key[:];row=[]
        for t,h in enumerate(word):
            assert h<(n if t==0 else k);row.append(board[h]);j=(h+d)%n;board[h],board[j]=board[j],board[h];board=board[-s:]+board[:-s]if s else board
        rows.append(row)
    return rows
def source():
    rng=random.Random(910000);key=list(range(29));rng.shuffle(key);words=[[14+i]+[rng.randrange(14)for _ in range(size-1)]for i,size in enumerate(LENGTHS)]
    rows=encrypt(words,key,PARAM)
    return dict(seed=910000,parameter=PARAM,key=key,words=words,rows=rows,key_sha256=digest(key),words_sha256=digest(words),rows_sha256=digest(rows),body_labels=len({c for row in rows for c in row[1:]}),body_heads=len({h for word in words for h in word[1:]}))
def library():
    dll=ctypes.CDLL(str(HERE/'anneal.dll'));I=ctypes.POINTER(ctypes.c_int);U=ctypes.POINTER(ctypes.c_uint64)
    dll.energy.argtypes=[ctypes.c_int]*5+[I,I,I];dll.energy.restype=ctypes.c_int
    dll.batch.argtypes=[ctypes.c_int]*5+[I,I,I,ctypes.c_double,U,ctypes.c_int,I,I,U];dll.batch.restype=ctypes.c_int
    return dll
def inputs(rows,key):
    ints=lambda x:(ctypes.c_int*len(x))(*x)
    return ints(list(map(len,rows))),ints([c for row in rows for c in row]),ints(key)
def score(rows,key,param):
    lengths,text,root=inputs(rows,key);return library().energy(*param,len(rows),lengths,text,root)
def native_batch(request):
    rows,param,key,T,seed,attempts=request;lengths,text,root=inputs(rows,key);best=(ctypes.c_int*param[0])();bestscore=ctypes.c_int();state=ctypes.c_uint64(seed);stats=(ctypes.c_uint64*5)()
    E=library().batch(*param,len(rows),lengths,text,root,T,ctypes.byref(state),attempts,best,ctypes.byref(bestscore),stats)
    return dict(key=list(root),energy=E,best_key=list(best),best_energy=bestscore.value,rng=state.value,stats=list(stats))
