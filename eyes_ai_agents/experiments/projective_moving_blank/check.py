"""Independent explicit point-permutation audit; does not import producer."""
import hashlib,json,random
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
P=83;INF=83
INV=[None]+[next(y for y in range(1,P) if x*y%P==1) for x in range(1,P)]
TRANS=[[p]+[(p-INV[x])%P for x in range(1,P)]+[p] for p in range(P)]
for p in range(P):TRANS[p][0]=INF
assert all(sorted(t)==list(range(84)) for t in TRANS)

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def init(a,b):return list(range(P))+[-1],[(a*x+b)%P for x in range(P)]+[INF]
def emit(state,word,allow_zero=False):
    board,frame=state;board=board[:];frame=frame[:];out=[]
    for p in word:
        assert 0<=p<P and (p or allow_zero)
        old=frame[INF];new=frame[p];assert board[old]==-1 and board[new]!=-1
        out.append(board[new]);board[old],board[new]=board[new],board[old]
        frame=[frame[x] for x in TRANS[p]]
    return out,(board,frame)
def read(state,row):
    board,frame=state;board=board[:];frame=frame[:];out=[]
    for c in row:
        new=board.index(c);p=frame.index(new);assert 0<p<P
        out.append(p);old=frame[INF];board[old],board[new]=board[new],board[old]
        frame=[frame[x] for x in TRANS[p]]
    return out,(board,frame)

def main():
    result=json.loads((HERE/'result.json').read_bytes());inp=json.loads((HERE/'inputs.json').read_bytes())
    for p,h in result['hashes'].items():assert sha(ROOT/p)==h
    corpus=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    assert inp['cases']['actual']['full']==corpus and sum(map(len,corpus.values()))==1036
    cuts=inp['cuts'];assert sum(cuts.values())==826
    rng=random.Random(794900);checks=0
    # Every affine initial frame has exactly the advertised post-first frame,
    # independent of b, even for an emitted tile initially at 0.
    for a in range(1,P):
        for b in range(P):
            board,frame=init(a,b)
            for p in range(1,P):
                c=frame[p]
                actual=[frame[x] for x in TRANS[p]]
                expected=[INF if x==0 else (c-a*INV[x])%P for x in range(P)]+[c]
                assert actual==expected
                checks+=1
    summaries={}
    for name,rec in result['results'].items():
        case=inp['cases'][name];rows=case['full'];counts=[]
        for a in range(1,P):
            b0=next(b for b in range(P) if all(row[0]!=b for row in rows.values()))
            tail=set()
            for n,row in rows.items():
                commands,_=read(init(a,b0),row[:cuts[n]]);tail.update(commands[1:])
            for b in range(P):
                first={(row[0]-b)*INV[a]%P for row in rows.values()}
                counts.append(84 if 0 in first else len(tail|first))
        assert counts==rec['counts'];minimum=min(counts);idx=counts.index(minimum)
        assert minimum==rec['minimum'] and rec['key']==[idx//P+1,idx%P]
        # Direct decoding at selected and twelve random keys checks reduction.
        valid=[i for i,c in enumerate(counts) if c!=84]
        for idx in [idx]+rng.sample(valid,12):
            a,b=idx//P+1,idx%P
            support=set()
            for n,row in rows.items():support.update(read(init(a,b),row[:cuts[n]])[0])
            assert len(support)==counts[idx]
        summaries[name]=dict(minimum=minimum,keys=len(counts),valid_keys=len(valid))
        if name.startswith('source'):
            a,b=case['key'];ka,kb=rec['key'];rename={};reverse={};states={}
            for n,row in rows.items():
                assert emit(init(a,b),case['commands'][n])[0]==row
                decoded,state=read(init(ka,kb),row[:cuts[n]]);states[n]=state
                for p,q in zip(case['commands'][n][:cuts[n]],decoded):
                    assert rename.get(p,q)==q and reverse.get(q,p)==p
                    rename[p]=q;reverse[q]=p
            assert {str(k):v for k,v in rename.items()}==rec['recovery']['rename']
            for n,row in rows.items():
                predicted=emit(states[n],[rename[p] for p in case['commands'][n][cuts[n]:]])[0]
                assert predicted==row[cuts[n]:]==rec['recovery']['predictions'][n]
            assert rec['recovery']['passed'] and rec['recovery']['reserved']==210
    # Physical inverse, universal immediate-return fact and equal-word covariance.
    for _ in range(100):
        states=[]
        for j in range(2):
            state=init(rng.randrange(1,P),rng.randrange(P));prefix=[rng.randrange(1,P) for _ in range(20)]
            ct,state=emit(state,prefix);states.append(state)
            for p in range(1,P):assert emit(state,[p])[0][0]!=ct[-1]
            assert emit(state,[0],True)[0][0]==ct[-1]
        (b1,f1),(b2,f2)=states
        mapping={b1[f1[x]]:b2[f2[x]] for x in range(P)}
        assert len(mapping)==83 and len(set(mapping.values()))==83
        word=[rng.randrange(1,P) for _ in range(40)]
        ct1,st1=emit(states[0],word);ct2,st2=emit(states[1],word)
        assert [mapping[c] for c in ct1]==ct2
        assert read(states[0],ct1)==(word,st1) and read(states[1],ct2)==(word,st2)
    audit=dict(passed=True,census=summaries,first_frame_checks=checks,covariance_roundtrips=100,
               hashes={p:sha(HERE/p) for p in ['PLAN.md','run.py','check.py','inputs.json','result.json']})
    (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n')
    print(json.dumps(audit,indent=2))

if __name__=='__main__':main()
