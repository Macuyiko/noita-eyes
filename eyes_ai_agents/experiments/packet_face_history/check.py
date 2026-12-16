"""Independent flat/packet codecs, history whitelist and complete proof audit."""
import collections,hashlib,importlib.util,itertools,json,random,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
dep=ROOT/'experiments/moving_local_faces/check.py';spec=importlib.util.spec_from_file_location('independent',dep)
ind=importlib.util.module_from_spec(spec);spec.loader.exec_module(ind)
def flat(word,key,packets):
    deck=list(key);out=[];perms=[]
    for command in word:
        b=command//2+1;f=command%2+1;c=b%(packets-1)+1;head=3*b+f;p=[]
        for x in range(1,3*packets):
            block,face=divmod(x,3)
            if block==0:target=3*b+(face+f)%3
            elif block==b:target=3*c+face
            elif block==c:target=face
            else:target=x
            p.append((head if target==0 else target)-1)
        assert sorted(p)==list(range(len(deck)));out.append(deck[head-1]);deck=[deck[i]for i in p];perms.append(p)
    for p in reversed(perms):
        old=[None]*len(deck)
        for x,y in enumerate(p):old[y]=deck[x]
        deck=old
    assert deck==list(key);return out
def packet_codec(word,key,packets):
    board=[None]+list(key);cards=[list(range(3*b,3*b+3))for b in range(packets)];out=[];origin={b:3*b for b in range(packets)}
    for command in word:
        b=command//2+1;f=command%2+1;c=b%(packets-1)+1
        for card in cards:assert card[0]==origin[min(card)//3]
        pivot=cards[0];selected=cards[b];bridge=cards[c];assert min(pivot)//3!=min(selected)//3
        target=selected[f];assert target!=origin[min(selected)//3];out.append(board[target]);oldblank=pivot[0]
        board[oldblank],board[target]=board[target],board[oldblank]
        cards[0]=selected[f:]+selected[:f];cards[b]=bridge;cards[c]=pivot;origin[min(selected)//3]=target
    for command in reversed(word):
        b=command//2+1;f=command%2+1;c=b%(packets-1)+1
        selected=cards[0][-f:]+cards[0][:-f];pivot=cards[c];bridge=cards[b]
        board[pivot[0]],board[cards[0][0]]=board[cards[0][0]],board[pivot[0]]
        cards[0]=pivot;cards[b]=selected;cards[c]=bridge
    assert board==[None]+list(key)and cards==[list(range(3*b,3*b+3))for b in range(packets)]
    return out
def paths(rows,external):
    out={};pairs={}
    for n,row in rows.items():
        board=[None]+list(range(83));blank=0;seq=[0];steps={}
        for i in range(int(external),len(row)):
            target=board.index(row[i]);steps[i]=[blank,target];board[blank],board[target]=board[target],board[blank];blank=target;seq.append(blank)
        out[n]=seq;pairs[n]=steps
    return out,pairs
def maps_from(pairs,trim):
    out=[]
    for a,s,e,b,t in [('E2',40,71,'E2',75),('E4',69,102,'W4',72),('W1',29+trim,57,'E2',34+trim),('E1',34,50,'W1',34)]:
        m={}
        for i in range(s,e):
            for x,y in zip(pairs[a][i],pairs[b][t+i-s]):assert m.get(x,y)==y;m[x]=y
        out.append(m)
    return out
def violation(packet,paths):
    members=set(packet)
    for name,seq in paths.items():
        previous=None
        for i,x in enumerate(seq):
            if i and x in members and seq[i-1]in members:return dict(kind='adjacent_packet',panel=name,visit_indices=[i-1,i])
            if x not in members:continue
            if previous is not None and seq[previous]==x:return dict(kind='same_face_return',panel=name,visit_indices=[previous,i])
            previous=i
    return None
def whitelist(n,paths):return [t for t in itertools.combinations(range(n),3)if violation(t,paths)is None]
def history(R,paths):return all(violation((x,R[x],R[R[x]]),paths)is None for x in range(len(R)))
def prepare(n,maps,white):
    classes,index,valid,rows=ind.build(n,maps);support={p for t in white for p in itertools.permutations(t,2)}
    valid=[ok and all(edge in support for edge in edges)for ok,edges in zip(valid,classes)]
    return classes,index,valid,rows
def options(state,model,white,row):
    classes,index,valid,rows=model;inverse={v:k for k,v in state.items()};out=[]
    for t in white:
        if row not in t:continue
        a,b=[v for v in t if v!=row]
        for y,z in [(a,b),(b,a)]:
            ids=[index[row,y],index[y,z],index[z,row]]
            if all(valid[c]and all(state.get(x,v)==v and inverse.get(v,x)==x for x,v in classes[c])for c in ids):out.append([y,z])
    return out
def apply(state,model,white,row,y,z):
    for a,b in [(row,y),(y,z),(z,row)]:
        state=ind.saturate(state,model[1][a,b],model)
        if state is None:return None
        for x,v in state.items():
            if v in state and tuple(sorted([x,v,state[v]]))not in white:return None
    return state
def proofcheck(proof,state,model,white):
    row=proof['row'];assert row not in state;opts=options(state,model,white,row)
    assert [pair for pair,p in proof['children']]==opts
    for (y,z),child in proof['children']:
        new=apply(state,model,white,row,y,z)
        if child is None:assert new is None
        else:assert new is not None;proofcheck(child,new,model,white)
def auditfit(n,maps,paths,fit,white=None):
    if white is None:white=whitelist(n,paths)
    assert len(white)==fit['allowed_triples']
    if fit['status']=='SAT':assert ind.valid(fit['R'],maps)and history(fit['R'],paths)and digest(fit['R'])==fit['key_sha256']
    elif fit['status']=='EXHAUSTED':proofcheck(fit['proof'],{},prepare(n,maps,white),set(white))
    else:assert fit['status']=='UNKNOWN'and fit['proof']is None
def main():
    begin=time.monotonic();rec=json.loads((HERE/'result.json').read_bytes());inp=json.loads((HERE/'inputs.json').read_bytes());tiny=json.loads((HERE/'tiny.json').read_bytes())
    for p,h in rec['hashes'].items():assert sha(ROOT/p)==h
    pspec=importlib.util.spec_from_file_location('prototype',HERE/'prototype.py');prototype=importlib.util.module_from_spec(pspec);pspec.loader.exec_module(prototype)
    codec=0
    for packets,length in [(3,5),(4,4)]:
        key=list(range(3*packets-1))
        for size in range(length+1):
            for word in itertools.product(range(2*(packets-1)),repeat=size):
                ct=flat(word,key,packets);assert packet_codec(word,key,packets)==ct==prototype.encrypt(word,key,packets)
                assert prototype.decrypt(ct,key,packets)==list(word)and all(a!=b for a,b in zip(ct,ct[1:]));codec+=1
    assert codec==rec['preflight']['exhaustive_words']==2920
    rng=random.Random(816999)
    for _ in range(32):
        key=rng.sample(range(83),83);rel=rng.sample(range(83),83);word=[rng.randrange(54)for _ in range(64)]
        a=flat(word,key,28);assert flat(word,[rel[x]for x in key],28)==[rel[x]for x in a]
    covers={n:[p for p in itertools.permutations(range(n))if all(p[i]!=i and p[p[p[i]]]==i for i in range(n))]for n in [6,9]};negative=0
    for case in tiny:
        n=case['n'];maps=[{int(k):v for k,v in m.items()}for m in case['maps']];truth=[p for p in covers[n]if ind.valid(p,maps)and history(p,case['paths'])]
        assert len(truth)==case['truth']and case['fit']['status']==('SAT'if truth else'EXHAUSTED');auditfit(n,maps,case['paths'],case['fit']);negative+=not truth
    assert len(tiny)==40
    packet_recovery=[]
    for src,fit in zip(inp['sources'],rec['sources'],strict=True):
        assert digest(src['key'])==src['key_sha256']and len(set(src['alphabet']))==37
        for n,word in src['inputs'].items():
            ct=flat(word,src['key'],28);assert packet_codec(word,src['key'],28)==ct==src['rows'][n][int(src['external']):]
            assert prototype.decrypt(ct,src['key'])==word
        assert len({c for n,row in src['rows'].items()for c in row[int(src['external']):]})==83 and len({c for w in src['inputs'].values()for c in w})==37
        for a,s,e,b,t in [('E2',40,71,'E2',75),('E4',69,102,'W4',72),('W1',29,57,'E2',34),('E1',34,50,'W1',34)]:
            k=int(src['external']);assert src['inputs'][a][s-k:e-k]==src['inputs'][b][t-k:t+e-s-k]
        pp,steps=paths(src['rows'],src['external']);ms=maps_from(steps,0);assert pp==src['paths']and ms==[{int(k):v for k,v in m.items()}for m in src['maps']]
        assert ind.valid(src['R'],ms)and history(src['R'],pp);auditfit(84,ms,pp,fit)
        packet=lambda R:{frozenset([x,R[x],R[R[x]]])for x in range(84)}
        recovered=packet(fit['R'])==packet(src['R']);assert recovered==fit['true_packet_partition'];packet_recovery.append(recovered)
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    certificates={};actual={}
    for external in [False,True]:
        pp,steps=paths(rows,external);white=whitelist(84,pp);assert all(0 not in t for t in white)
        cert=[]
        for a,b in itertools.combinations(range(1,84),2):
            packet=(0,a,b);f=violation(packet,pp);assert f is not None;seq=pp[f['panel']];i,j=f['visit_indices']
            assert seq[i]in packet and seq[j]in packet
            if f['kind']=='adjacent_packet':assert j==i+1
            else:assert seq[i]==seq[j]and not set(seq[i+1:j])&set(packet)
            cert.append(dict(packet=list(packet),**f))
        assert len(cert)==3403
        certificates[f'raw{int(external)}']=dict(unsupported_token=0,allowed_triples=white,rejections=cert,
            coordinates=f'blank visit index k = state after k encrypted cells; preceding raw symbol index k-1+{int(external)}')
        for trim in [0,1]:
            name=f'raw{int(external)}_h5trim{trim}';fit=rec['actual'][name];ms=maps_from(steps,trim);auditfit(84,ms,pp,fit,white)
            assert fit['status']=='EXHAUSTED';actual[name]=dict(allowed_triples=len(white),nodes=fit['nodes'],history_only_no_blank_packet=True)
    (HERE/'history_only_certificate.json').write_text(json.dumps(certificates,indent=2)+'\n')
    report=dict(passed=True,codec_words=codec,tiny=40,tiny_negative_proofs=negative,source_partition_recovered=packet_recovery,actual=actual,
        result_sha256=sha(HERE/'result.json'),checker_sha256=sha(Path(__file__)),independent_face_auditor_sha256=sha(dep),
        history_only_certificate_sha256=sha(HERE/'history_only_certificate.json'),seconds=time.monotonic()-begin)
    (HERE/'audit.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
