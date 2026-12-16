"""Independent packet-list/flat-slot codecs and oriented-packet counterexamples."""
import hashlib,importlib.util,itertools,json,random,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
def rotate(card,k):k%=3;return card[k:]+card[:k]
def packet_codec(word,key,packets,clock):
    board=[None]+list(key);cards=[list(range(3*b,3*b+3))for b in range(packets)];out=[];visits=[0];allowed=[v for v in range(3)if v!=clock]
    for command in word:
        b=command//2+1;f=allowed[command%2];c=b%(packets-1)+1;oldblank=cards[0][0];target=cards[b][(clock+f)%3]
        out.append(board[target]);board[oldblank],board[target]=board[target],board[oldblank];visits.append(target)
        pivot,selected,bridge=cards[0],cards[b],cards[c];cards[0],cards[b],cards[c]=selected,bridge,pivot
        cards=[rotate(card,clock)for card in cards];cards[0]=rotate(cards[0],f);assert cards[0][0]==target
    last={}
    for k,x in enumerate(visits):
        block,face=divmod(x,3)
        if block in last:
            j,old=last[block];assert k-j>=2 and (face-old-clock*(k-j))%3!=clock
        last[block]=(k,face)
    for command in reversed(word):
        b=command//2+1;f=allowed[command%2];c=b%(packets-1)+1;blank=cards[0][0]
        cards[0]=rotate(cards[0],-f);cards=[rotate(card,-clock)for card in cards]
        selected,bridge,pivot=cards[0],cards[b],cards[c];board[pivot[0]],board[blank]=board[blank],board[pivot[0]]
        cards[0],cards[b],cards[c]=pivot,selected,bridge
    assert board==[None]+list(key)and cards==[list(range(3*b,3*b+3))for b in range(packets)]
    return out
def permutation(command,packets,clock):
    b=command//2+1;f=[v for v in range(3)if v!=clock][command%2];c=b%(packets-1)+1;head=3*b+(clock+f)%3;out=[]
    for x in range(1,3*packets):
        block,face=divmod(x,3)
        if block==0:dest=b
        elif block==b:dest=c
        elif block==c:dest=0
        else:dest=block
        target=3*dest+(face+clock+(f if block==0 else 0))%3;out.append((head if target==0 else target)-1)
    assert sorted(out)==list(range(len(out)));return head-1,out
def flat(word,key,packets,clock):
    deck=list(key);out=[];ps=[]
    for command in word:
        head,p=permutation(command,packets,clock);out.append(deck[head]);deck=[deck[i]for i in p];ps.append(p)
    for p in reversed(ps):
        old=[None]*len(deck)
        for x,y in enumerate(p):old[y]=deck[x]
        deck=old
    assert deck==list(key);return out
def paths(rows,external):
    out={}
    for name,row in rows.items():
        board=[None]+list(range(83));blank=0;seq=[0]
        for symbol in row[int(external):]:
            target=board.index(symbol);board[blank],board[target]=board[target],board[blank];blank=target;seq.append(blank)
        out[name]=seq
    return out
def feasible(packet,clock,pp):
    coord={x:i for i,x in enumerate(packet)}
    for seq in pp.values():
        visits=[(i,coord[x])for i,x in enumerate(seq)if x in coord]
        for (j,a),(k,b)in zip(visits,visits[1:]):
            if k-j==1 or (b-a-clock*(k-j))%3==clock:return False
    return True
def audit_screen(rows,external,clock,fit):
    assert fit['status']in ['SAT','EXHAUSTED'];pp=paths(rows,external);expected={(0,a,b)for a,b in itertools.permutations(range(1,84),2)}
    saved=set(map(tuple,fit['survivors']));rejected={tuple(r['packet']):r for r in fit['rejected']}
    assert len(saved)==len(fit['survivors'])and len(rejected)==len(fit['rejected'])and not saved&set(rejected)and saved|set(rejected)==expected
    for packet in expected:assert feasible(packet,clock,pp)==(packet in saved)
    for packet,f in rejected.items():
        seq=pp[f['panel']];j,k=f['visits'];coord={x:i for i,x in enumerate(packet)}
        assert seq[j]in coord and seq[k]in coord and not set(seq[j+1:k])&set(packet)
        if f['kind']=='adjacent_packet':assert k==j+1
        else:
            assert f['kind']=='forbidden_phase'and (coord[seq[k]]-coord[seq[j]]-clock*(k-j))%3==clock
            assert f['delta']==(coord[seq[k]]-coord[seq[j]])%3
    assert (fit['status']=='SAT')==bool(saved);return len(saved)
def main():
    begin=time.monotonic();rec=json.loads((HERE/'result.json').read_bytes());inp=json.loads((HERE/'inputs.json').read_bytes())
    for p,h in rec['hashes'].items():assert sha(ROOT/p)==h
    spec=importlib.util.spec_from_file_location('prototype',HERE/'prototype.py');P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
    oldpath=ROOT/'experiments/packet_face_history/prototype.py';s=importlib.util.spec_from_file_location('old',oldpath);old=importlib.util.module_from_spec(s);s.loader.exec_module(old)
    words=0;rng=random.Random(817999)
    for clock in range(3):
        for packets,length in [(3,5),(4,4)]:
            key=list(range(3*packets-1));ops=[P.operation(c,packets,clock)for c in range(2*(packets-1))]
            assert not {p[0]for p in ops}&{p.index(0)for p in ops}
            if clock==0:assert ops==[old.operation(c,packets)for c in range(2*(packets-1))]
            for size in range(length+1):
                for word in itertools.product(range(2*(packets-1)),repeat=size):
                    ct=flat(word,key,packets,clock);assert packet_codec(word,key,packets,clock)==P.encrypt(word,key,packets,clock)==ct
                    assert P.decrypt(ct,key,packets,clock)==list(word)and all(a!=b for a,b in zip(ct,ct[1:]));words+=1
        for _ in range(32):
            key=rng.sample(range(83),83);rel=rng.sample(range(83),83);word=[rng.randrange(54)for _ in range(64)]
            a=flat(word,key,28,clock);assert flat(word,[rel[x]for x in key],28,clock)==[rel[x]for x in a]
    assert words==rec['preflight']['words']==8760 and rec['preflight']['covariance']==96
    sourcehits=[]
    for src,fit in zip(inp['sources'],rec['sources'],strict=True):
        assert digest(src['key'])==src['key_sha256']and len(set(src['alphabet']))==37
        for name,word in src['inputs'].items():
            ct=flat(word,src['key'],28,src['clock']);assert packet_codec(word,src['key'],28,src['clock'])==ct==src['rows'][name][int(src['external']):]
            assert P.decrypt(ct,src['key'],clock=src['clock'])==word
        assert len({x for name,row in src['rows'].items()for x in row[int(src['external']):]})==83 and len({c for w in src['inputs'].values()for c in w})==37
        for a,s,e,b,t in [('E2',40,71,'E2',75),('E4',69,102,'W4',72),('W1',29,57,'E2',34),('E1',34,50,'W1',34)]:
            k=int(src['external']);assert src['inputs'][a][s-k:e-k]==src['inputs'][b][t-k:t+e-s-k]
        true=[0,src['key'][0]+1,src['key'][1]+1];assert true==src['true_blank_packet']
        hits=audit_screen(src['rows'],src['external'],src['clock'],fit);assert true in fit['survivors'];sourcehits.append(hits)
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036;actual={}
    for external in [False,True]:
        for clock in [1,2]:
            name=f'raw{int(external)}_clock{clock}';fit=rec['actual'][name];assert audit_screen(rows,external,clock,fit)==0
            actual[name]=dict(status='EXHAUSTED',oriented_packets=6806)
    report=dict(passed=True,codec_words=words,covariance=96,source_blank_packets=sourcehits,actual=actual,
        result_sha256=sha(HERE/'result.json'),checker_sha256=sha(Path(__file__)),seconds=time.monotonic()-begin)
    (HERE/'audit.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
