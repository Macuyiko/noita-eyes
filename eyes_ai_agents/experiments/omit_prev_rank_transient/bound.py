import hashlib
import itertools
import json
import random
from pathlib import Path

HERE=Path(__file__).resolve().parent
CORPUS=HERE.parents[1]/'data/corpus.json'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def solve(rows,width,stride,trigger,cap):
    n=len(trigger)
    read_labels=[[-1]*n for _ in range(2)]
    origin_labels=[[-1]*n for _ in range(2)]
    updates=[trigger,[(i+stride)%n for i in range(n)]]
    inverse=[[p.index(i) for i in range(n)] for p in updates]
    nodes=0
    max_length=0
    witness=None
    blanks=tuple(range(n))

    def step(t,state,rank,orientation,word,slots,origin_trace):
        nonlocal nodes,max_length,witness
        if nodes==cap:
            return False
        nodes+=1
        s=(rank+orientation,rank+1-orientation)
        origin=[state[j] for j in s]
        old=[rows[0][t],rows[1][t]]
        new=[read_labels[a][v]<0 for a,v in enumerate(old)]
        for a,(label,o,unseen) in enumerate(zip(old,origin,new)):
            if unseen and origin_labels[a][o]>=0:
                return True
            if not unseen and read_labels[a][label]!=o:
                return True
        for a,(label,o,unseen) in enumerate(zip(old,origin,new)):
            if unseen:
                read_labels[a][label]=o
                origin_labels[a][o]=label
        word.append(rank)
        slots.append(s)
        origin_trace.append(origin)
        complete=True
        if t+1>max_length:
            max_length=t+1
            witness=dict(ranks=word.copy(),slots=slots.copy(),origins=origin_trace.copy())
        if t+1<len(rows[0]):
            z=int(rank!=0)
            q0,q1=[inverse[z][j] for j in s]
            lo,hi=min(q0,q1),max(q0,q1)
            new_state=tuple(state[i] for i in updates[z])
            for nxt in range(lo,min(hi,width)):
                if not step(t+1,new_state,nxt,int(q0<q1),word,slots,origin_trace):
                    complete=False
                    break
        for a,(label,o,unseen) in enumerate(zip(old,origin,new)):
            if unseen:
                read_labels[a][label]=origin_labels[a][o]=-1
        word.pop()
        slots.pop()
        origin_trace.pop()
        return complete

    exhausted=all(step(0,blanks,p,sign,[],[],[]) for p in range(width) for sign in (0,1))
    return dict(exhausted=exhausted,max_observed=max_length,nodes=nodes,witness=witness)


def oracle(rows,width,stride,trigger):
    n=len(trigger)
    best=0
    for length in range(1,len(rows[0])+1):
        fit=False
        for word in itertools.product(range(width),repeat=length):
            for a,b in itertools.permutations(range(n),2):
                deck=list(range(n))
                prev=[a,b]
                emitted=[[],[]]
                for rank in word:
                    slot=[rank+int(rank>=deck.index(label)) for label in prev]
                    if slot[0]==slot[1]:
                        break
                    prev=[deck[j] for j in slot]
                    for seq,label in zip(emitted,prev):
                        seq.append(label)
                    deck=[deck[j] for j in trigger] if rank==0 else deck[stride:]+deck[:stride]
                if all(len(seq)==length and len(set(seq))==len(set(row[:length]))==
                       len(set(zip(seq,row[:length]))) for seq,row in zip(emitted,rows)):
                    fit=True
                    break
            if fit:
                break
        if not fit:
            return best
        best=length
    return best


def main():
    raw=CORPUS.read_bytes()
    full=json.loads(raw)['full']
    assert sum(map(len,full.values()))==1036
    tested=(HERE/'result.json').read_bytes()
    result=json.loads(tested)
    assert result['corpus_sha256']==sha(raw)
    rng=random.Random(1215009)
    tiny=[]
    for i in range(30):
        n=4+(i%2)
        width=n-1
        stride=i%n
        trigger=rng.sample(range(n),n)
        rows=[rng.choices(range(n),k=4) for _ in range(2)]
        a=solve(rows,width,stride,trigger,100000)
        assert a['exhausted']
        assert a['max_observed']==oracle(rows,width,stride,trigger)
        tiny.append(a['max_observed'])
    assert len(set(tiny))>1
    windows={
        'H5':[full['W1'][29:57],full['E2'][34:62]],
        'W1S':[full['W1'][33:66],full['W1'][63:96]],
    }
    trials={}
    for rec in result['eyes']['records']:
        rule=rec['rule']
        trials[rule['label']]={name:solve(rows,rule['K'],rule['stride'],rule['trigger'],100000)
                               for name,rows in windows.items()}
    out=dict(corpus_sha256=sha(raw),source_sha256=sha(Path(__file__).read_bytes()),
             input_sha256=sha(tested),tiny=tiny,trials=trials)
    (HERE/'bound.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
    print({label:{k:(v['max_observed'],v['nodes'],v['exhausted']) for k,v in runs.items()}
           for label,runs in trials.items()},flush=True)


if __name__=='__main__':
    main()
