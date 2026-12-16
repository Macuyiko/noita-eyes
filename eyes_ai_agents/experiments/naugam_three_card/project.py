import collections, ctypes, hashlib, itertools, json, pathlib, time
import numpy as np

HERE=pathlib.Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def save(name,obj): (HERE/name).write_text(json.dumps(obj,indent=2)+'\n')

def tables(p,d,s,k):
    a=np.indices((p,p,p),dtype=np.int32).reshape(3,-1)
    valid=(a[0]!=a[1])&(a[0]!=a[2])&(a[1]!=a[2])
    def index(b):return (b[0]*p+b[1])*p+b[2]
    wild=[]; masks=[]
    # Category 0: no tracked card is the passive partner.
    free=np.zeros(p**3,dtype=np.int16)
    for h in range(k):
        free+=np.all(a!=h,axis=0)&np.all(a!=(h+d)%p,axis=0)
    wild.append(index((a+s)%p));masks.append(valid&(free>0))
    for j in range(3):
        h=(a[j]-d)%p
        b=(a+s)%p;b[j]=(h+s)%p
        wild.append(index(b));masks.append(valid&(h<k)&np.all(a!=h,axis=0))
    tracked=[]; tm=[]
    for j in range(3):
        h=a[j];partner=(h+d)%p;b=(a+s)%p
        for q in range(3):b[q]=np.where(a[q]==partner,(h+s)%p,b[q])
        b[j]=(partner+s)%p
        tracked.append(index(b));tm.append(valid&(h<k))
    return a,valid,wild,masks,tracked,tm

def layers(rows,labels,param,path=None,key=None,words=None,budget=300):
    start=time.perf_counter();p,d,s,k=param
    a,valid,wild,masks,tr,tm=tables(*param)
    common=valid.copy();counts=[];known=0
    out=path.open('wb') if path else None
    try:
        for rn,row in enumerate(rows):
            trajectory=[]
            if key is not None:
                deck=list(key)
                for h,c in zip(words[rn],row):
                    assert 0<=h<k and deck[h]==c
                    trajectory.append(tuple(deck.index(c0)for c0 in labels))
                    q=(h+d)%p;deck[h],deck[q]=deck[q],deck[h]
                    deck=deck[-s:]+deck[:-s]if s else deck
            nxt=valid.copy()
            for t in range(len(row)-1,-1,-1):
                if time.perf_counter()-start>budget:raise TimeoutError('projection budget')
                c=row[t]
                if c in labels:
                    j=labels.index(c);cur=tm[j]&nxt[tr[j]]
                else:
                    cur=np.zeros(p**3,dtype=bool)
                    for dest,mask in zip(wild,masks):cur|=mask&nxt[dest]
                if trajectory:
                    x,y,z=trajectory[t];assert cur[(x*p+y)*p+z];known+=1
                if out:out.write(np.packbits(cur,bitorder='little').tobytes())
                nxt=cur
            common&=nxt;counts.append(int(nxt.sum()))
        return common,dict(panel_root_counts=counts,intersection=int(common.sum()),
                           seconds=time.perf_counter()-start,known_states=known)
    finally:
        if out:out.close()

def literal(row,labels,param):
    p,d,s,k=param
    states=list(itertools.permutations(range(p),3))
    allowed=set(states)
    for c in reversed(row):
        prev=set()
        for state in states:
            for h in range(k):
                if c in labels:
                    if state[labels.index(c)]!=h:continue
                elif h in state:continue
                dest=tuple(((h+d if x==h else h if x==(h+d)%p else x)+s)%p for x in state)
                if dest in allowed:prev.add(state);break
        allowed=prev
    return allowed

def preflight():
    total=0;cases=0
    for p,k in [(5,2),(7,3)]:
        for d,s in itertools.product(range(p),repeat=2):
            rows=[[0,1,3,2,4,1],[4,2,0,3,1],[0,0]]
            labels=[0,1,2]
            for row in rows:
                result,_=layers([row],labels,(p,d,s,k))
                want=literal(row,labels,(p,d,s,k))
                got={t for t in itertools.permutations(range(p),3)if result[(t[0]*p+t[1])*p+t[2]]}
                assert got==want,(p,d,s,row)
                cases+=1;total+=p*(p-1)*(p-2)
    # A selected tracked double must be impossible in no-double settings.
    for param in [(5,1,1,2),(7,2,1,3),(83,34,7,41)]:
        _,rec=layers([[0,0]],[0,1,2],param);assert rec['intersection']==0
    return dict(status='PASS',cases=cases,initial_states=total,tracked_double_negative=True)

def main():
    assert not(HERE/'result.json').exists(),'frozen run exists'
    save('preflight.json',preflight());print('PREFLIGHT PASS',flush=True)
    corpus=ROOT/'data/corpus.json'
    assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    raw=json.loads(corpus.read_bytes());actual=[raw['full'][n]for n in raw['names']]
    sourcepath=ROOT/'experiments/naugam_two_card_tree/sources.json'
    source=json.loads(sourcepath.read_bytes())[1];assert source['seed']==827000
    controlpath=ROOT/'experiments/naugam_fixed_origin_s7/control_rows.json'
    control=json.loads(controlpath.read_bytes());param=(83,34,7,41)
    lib=ctypes.CDLL(str(HERE/'reference.dll'))
    lib.check.argtypes=[ctypes.c_int]*4+[ctypes.POINTER(ctypes.c_int)]*3+[ctypes.c_int,ctypes.c_char_p,ctypes.POINTER(ctypes.c_ubyte),ctypes.c_double]
    lib.check.restype=ctypes.c_longlong
    result=dict(parameter=param,coordinates='zero-based/header-inclusive/half-open',
                previous_exposure='all data/control and N880 outcome exposed; no holdout',cases=[])
    for name,rows in [('control',control),('actual',actual)]:
        assert len(rows)==9 and sum(map(len,rows))==1036
        freq=collections.Counter(c for row in rows for c in row)
        labels=sorted(freq,key=lambda c:(-freq[c],c))[:3]
        path=HERE/(name+'_layers.bin')
        common,rec=layers(rows,labels,param,path,source['key']if name=='control'else None,source['inputs']if name=='control'else None)
        rec.update(name=name,labels=labels,frequencies=[freq[c]for c in labels],cells=1036)
        rootpath=HERE/(name+'_roots.bin');rootpath.write_bytes(np.packbits(common,bitorder='little').tobytes())
        flat=[c for row in rows for c in row];ints=lambda x:(ctypes.c_int*len(x))(*x)
        output=(ctypes.c_ubyte*len(common))();start=time.perf_counter()
        checked=lib.check(*param,ints(labels),ints(flat),ints(list(map(len,rows))),len(rows),str(path).encode(),output,300.)
        assert checked==1036,checked
        assert np.array_equal(np.frombuffer(output,dtype=np.uint8).astype(bool),common)
        rec.update(independent_layers_checked=checked,independent_seconds=time.perf_counter()-start,
                   layer_sha256=sha(path),root_sha256=sha(rootpath))
        if name=='control':
            xyz=[source['key'].index(c)for c in labels];idx=(xyz[0]*83+xyz[1])*83+xyz[2]
            assert common[idx];rec['true_root_survives']=True;rec['true_root_positions']=xyz
        result['cases'].append(rec);print(json.dumps(rec),flush=True)
    paths=[HERE/'PLAN.md',HERE/'project.py',HERE/'reference.c',HERE/'reference.dll',HERE/'build.json',corpus,sourcepath,controlpath]
    result['hashes']={str(p.relative_to(ROOT)):sha(p)for p in paths}
    result['status']='PASS';save('result.json',result)

if __name__=='__main__':main()
