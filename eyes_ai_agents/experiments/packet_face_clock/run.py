import hashlib,importlib.util,itertools,json,random,time
from pathlib import Path
import prototype as P
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
WINDOWS=[('E2',40,71,'E2',75),('E4',69,102,'W4',72),('W1',29,57,'E2',34),('E1',34,50,'W1',34)]
def paths(rows,external):
    out={}
    for n,row in rows.items():
        loc=list(range(1,84));blank=0;seq=[0]
        for c in row[int(external):]:target=loc[c];loc[c],blank=blank,target;seq.append(blank)
        out[n]=seq
    return out
def violation(packet,clock,paths):
    phase={x:i for i,x in enumerate(packet)}
    for name,seq in paths.items():
        previous=None
        for i,x in enumerate(seq):
            if x not in phase:continue
            if previous is not None:
                j,y=previous
                if i==j+1:return dict(kind='adjacent_packet',panel=name,visits=[j,i])
                delta=(phase[x]-phase[y])%3
                if delta==clock*(i-j+1)%3:return dict(kind='forbidden_phase',panel=name,visits=[j,i],delta=delta)
            previous=(i,x)
    return None
def screen(rows,external,clock):
    begin=time.monotonic();pp=paths(rows,external);survivors=[];rejected=[]
    for a,b in itertools.combinations(range(1,84),2):
        for packet in [(0,a,b),(0,b,a)]:
            if time.monotonic()-begin>=60:return dict(status='UNKNOWN',survivors=survivors,rejected=rejected,seconds=time.monotonic()-begin)
            f=violation(packet,clock,pp)
            if f is None:survivors.append(packet)
            else:rejected.append(dict(packet=packet,**f))
    return dict(status='SAT'if survivors else'EXHAUSTED',survivors=survivors,rejected=rejected,seconds=time.monotonic()-begin)
def source(rows,seed,external,clock):
    rng=random.Random(seed);key=rng.sample(range(83),83);alphabet=list(range(0,54,2))+[2*b+1 for b in rng.sample(range(27),10)]
    parent={(n,t):(n,t)for n,r in rows.items()for t in range(int(external),len(r))}
    def find(x):
        while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
        return x
    for a,s,e,b,t in WINDOWS:
        for k in range(e-s):parent[find((b,t+k))]=find((a,s+k))
    draws={r:rng.choice(alphabet)for r in sorted({find(x)for x in parent})};inputs={};data={}
    for n,row in rows.items():
        word=[draws[find((n,t))]for t in range(int(external),len(row))];ct=P.encrypt(word,key,clock=clock);assert P.decrypt(ct,key,clock=clock)==word
        inputs[n]=word;data[n]=([rng.randrange(83)]if external else[])+ct
    assert len({c for n,row in data.items()for c in row[int(external):]})==83 and len({c for w in inputs.values()for c in w})==37
    chart=[0]+[key.index(c)+1 for c in range(83)];inv={v:k for k,v in enumerate(chart)};packet=[0,inv[1],inv[2]]
    assert violation(packet,clock,paths(data,external))is None
    return dict(seed=seed,external=external,clock=clock,key=key,key_sha256=digest(key),alphabet=alphabet,inputs=inputs,rows=data,true_blank_packet=packet)
def main():
    begin=time.monotonic();oldpath=ROOT/'experiments/packet_face_history/prototype.py';spec=importlib.util.spec_from_file_location('old',oldpath);old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
    words=0;rng=random.Random(817999)
    for clock in range(3):
        for packets,length in [(3,5),(4,4)]:
            key=list(range(3*packets-1));ops=[P.operation(c,packets,clock)for c in range(2*(packets-1))]
            assert not {p[0]for p in ops}&{p.index(0)for p in ops}
            if clock==0:assert ops==[old.operation(c,packets)for c in range(2*(packets-1))]
            for size in range(length+1):
                for word in itertools.product(range(2*(packets-1)),repeat=size):
                    ct=P.encrypt(word,key,packets,clock);assert P.decrypt(ct,key,packets,clock)==list(word)and all(a!=b for a,b in zip(ct,ct[1:]))
                    board,frame=P.initial(key,packets)
                    for command in word:frame,_=P.step(board,frame,command,packets,clock)
                    for command in reversed(word):frame=P.undo(board,frame,command,packets,clock)
                    assert board==[None]+key and frame==list(range(3*packets));words+=1
        for _ in range(32):
            key=rng.sample(range(83),83);rel=rng.sample(range(83),83);word=[rng.randrange(54)for _ in range(64)]
            assert P.encrypt(word,[rel[x]for x in key],clock=clock)==[rel[x]for x in P.encrypt(word,key,clock=clock)]
    corpus=ROOT/'data/corpus.json';rows=json.loads(corpus.read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    sources=[source(rows,817000+i,bool(i),i+1)for i in range(2)];sourcefits=[]
    for src in sources:
        f=screen(src['rows'],src['external'],src['clock']);assert f['status']=='SAT'and tuple(src['true_blank_packet'])in f['survivors'];sourcefits.append(f)
        print('SOURCE',src['seed'],'blank packets',len(f['survivors']),flush=True)
    inp=dict(sources=sources);(HERE/'inputs.json').write_text(json.dumps(inp,indent=2)+'\n');actual={}
    for external in [False,True]:
        for clock in [1,2]:
            name=f'raw{int(external)}_clock{clock}';actual[name]=screen(rows,external,clock);f=actual[name]
            print(name,f['status'],'survivors',len(f['survivors']),'rejected',len(f['rejected']),flush=True)
    paths=[corpus,HERE/'PLAN.md',HERE/'run.py',HERE/'prototype.py',HERE/'inputs.json',oldpath]
    result=dict(preflight=dict(words=words,covariance=96),sources=sourcefits,actual=actual,seconds=time.monotonic()-begin,
        hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p)for p in paths})
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n');print('DONE',round(result['seconds'],3),flush=True)
if __name__=='__main__':main()
