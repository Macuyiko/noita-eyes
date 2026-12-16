import ctypes,hashlib,json,math,pathlib
import numpy as np
HERE=pathlib.Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(name,obj):(HERE/name).write_text(json.dumps(obj,indent=2)+'\n')
def loadlib():
    lib=ctypes.CDLL(str(HERE/'search.dll'));ip=ctypes.POINTER(ctypes.c_int)
    lib.solve.argtypes=[ctypes.c_int]*5+[ip,ip,ctypes.c_double,ctypes.c_uint64]+[ctypes.c_int]*4+[ip,ctypes.POINTER(ctypes.c_ubyte),ip,ctypes.POINTER(ctypes.c_uint64),ctypes.c_char_p,ctypes.c_int,ctypes.c_char_p,ip]
    lib.solve.restype=ctypes.c_int;return lib
def call(lib,rows,param,seconds=10,cap=1000000,job=0,jobs=1,enumerate=False,prune=True,stop=None,dump=None,learning=True,proof=None,guide=None):
    p,d,s,k=param;ints=lambda x:(ctypes.c_int*len(x))(*x)
    if stop is None:stop=ctypes.c_int(0)
    mask=(ctypes.c_ubyte*math.factorial(p))()if enumerate else None
    first=(ctypes.c_int*p)();stats=(ctypes.c_uint64*8)()
    status=lib.solve(p,d,s,k,len(rows),ints(list(map(len,rows))),ints([c for row in rows for c in row]),
        seconds,cap,job,jobs,int(enumerate),int(prune),ctypes.byref(stop),mask,first,stats,str(dump).encode()if dump else None,
        int(learning),str(proof).encode()if proof else None,ints(guide)if guide is not None else None)
    assert status in [0,1,2,3],status
    return dict(status=status,nodes=int(stats[0]),failures=int(stats[1]),forced=int(stats[2]),keys=int(stats[3]),
        first_key=list(first)if stats[3]else None,mask=bytes(mask)if mask is not None else None,job=job,
        learned=int(stats[4]),learning_hits=int(stats[5]),head_failures=int(stats[6]),suffix_failures=int(stats[7]))

def encrypt(words,key,param):
    p,d,s,k=param;result=[]
    for word in words:
        deck=list(key);row=[]
        for h in word:
            assert h<k;row.append(deck[h]);q=(h+d)%p;deck[h],deck[q]=deck[q],deck[h]
            deck=deck[-s:]+deck[:-s]if s else deck
        result.append(row)
    return result
def decode(rows,key,param):
    p,d,s,k=param;result=[]
    for row in rows:
        deck=list(key);word=[]
        for c in row:
            h=deck.index(c)
            if h>=k:return None
            word.append(h);q=(h+d)%p;deck[h],deck[q]=deck[q],deck[h]
            deck=deck[-s:]+deck[:-s]if s else deck
        result.append(word)
    return result

def check_suffix(path,rows,param):
    p,d,s,k=param;T=sum(len(row)+1 for row in rows);stored=np.frombuffer(path.read_bytes(),dtype=np.uint8).reshape(p,T,p)
    expected=np.zeros((p,T,p),dtype=np.uint8);q=np.arange(p);labels=np.arange(p)[:,None];offset=0
    destinations=[]
    for h in range(k):
        # Literal single-card swap and physical rotation for each possible head.
        dest=np.array([((h+d)%p if x==h else h if x==(h+d)%p else x)+s for x in range(p)])%p
        destinations.append(dest)
    for row in rows:
        expected[:,offset+len(row),:]=1
        for t in range(len(row)-1,-1,-1):
            nxt=expected[:,offset+t+1,:];allowed=np.zeros((p,p),dtype=bool)
            for h,dest in enumerate(destinations):
                emit_allowed=np.where(labels==row[t],q==h,q!=h)
                allowed|=nxt[:,dest].astype(bool)&emit_allowed
            expected[:,offset+t,:]=allowed
        offset+=len(row)+1
    assert np.array_equal(stored,expected)
    return dict(entries=int(expected.size),sha256=sha(path))
