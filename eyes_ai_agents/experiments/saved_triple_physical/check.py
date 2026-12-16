"""Literal tile-board audit with independent stable-sort history heads."""
import hashlib,itertools,json,math
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
inp=json.loads((HERE/'inputs.json').read_bytes());r=json.loads((HERE/'result.json').read_bytes())
for p,h in r['hashes'].items():assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h,p
assert inp['actual']['full']==json.loads((ROOT/'data/corpus.json').read_bytes())['full']
assert sum(map(len,inp['actual']['full'].values()))==1036
T=list(itertools.combinations(range(9),3));M=[sum(1<<c for c in t) for t in T]
reverse=set()
for selected in T[1:]:
    after=list(selected)+[c for c in range(9) if c not in selected]
    reverse.add(tuple(sorted(after.index(c) for c in range(3))))
allowed=[t for t in T if t!=(0,1,2) and t not in reverse]
assert len(allowed)==80 and reverse=={(0,1,3),(0,3,4),(3,4,5)}
frames=[f+t for f in itertools.permutations(range(3)) for t in itertools.permutations(range(3,9))]
windows=[('E2',40,71,'E2',75),('E4',58,90,'E5',59),
         ('E4',69,102,'W4',72),('E1',34,50,'W1',34)]
keep=[0,2,3]

def board_from_chart(chart):
    b=[None]*84
    for token,mask in enumerate(chart):b[M.index(mask)]=token-1
    return b

def paths(chart,rows):
    result={}
    for n,row in rows.items():
        board=board_from_chart(chart);history=[0]*9;events=[];initial_tokens=[]
        for time,c in enumerate(row):
            target=board.index(c);blank=board.index(-1)
            initial_tokens.append((chart.index(M[blank]),chart.index(M[target])))
            events.append(dict(target=T[target],history=history.copy(),blank=T[blank]))
            board[blank],board[target]=board[target],board[blank]
            # Most recent selection must dominate older selections. Give
            # this event the next higher bit, rather than appending a low bit.
            for card in range(9):history[card]+=(1<<time)*int(card in T[target])
        result[n]=dict(events=events,tokens=initial_tokens)
    return result

def physical_key(chart,head0,words,rows):
    """Full forward and backward board replay, independent of history sorting."""
    for n,row in rows.items():
        initial=board_from_chart(chart);board=initial.copy();head=list(head0);out=[]
        for command in words[n]:
            pos=allowed[command];old=T.index(tuple(sorted(head[:3])))
            head=[head[i] for i in pos]+[v for i,v in enumerate(head) if i not in pos]
            new=T.index(tuple(sorted(head[:3])))
            out.append(board[new]);board[old],board[new]=board[new],board[old]
        assert out==row
        for command in reversed(words[n]):
            pos=allowed[command];order=list(pos)+[i for i in range(9) if i not in pos]
            prev=[None]*9
            for j,i in enumerate(order):prev[i]=head[j]
            old=T.index(tuple(sorted(prev[:3])));new=T.index(tuple(sorted(head[:3])))
            board[old],board[new]=board[new],board[old];head=prev
        assert board==initial and head==list(head0)

receipts={}
for name,data in inp.items():
    chart=data['chart'];rows=data['full'];assert sorted(chart)==sorted(M) and chart[0]==7
    traces=paths(chart,rows);active={0}
    for w in keep:
        a,s,e,b,t=windows[w]
        for k in range(e-s):active.update(traces[a]['tokens'][s+k]+traces[b]['tokens'][t+k])
    free=sorted(set(range(84))-active)
    firstfree={n:next((i for i,(_,target) in enumerate(v['tokens']) if target in free),len(v['tokens'])) for n,v in traces.items()}
    assert free==r['results'][name]['free_tokens'] and firstfree==r['results'][name]['first_free']
    suffix={};coalescence={}
    def command(event,head0):
        rank={card:i for i,card in enumerate(head0)}
        head=sorted(range(9),key=lambda c:(-event['history'][c],rank[c]))
        assert tuple(sorted(head[:3]))==event['blank']
        pos=tuple(i for i,c in enumerate(head) if c in event['target'])
        return allowed.index(pos) if pos in allowed else None,pos
    # Once all nine binary histories differ, subsequent heads have no initial
    # frame dependence. Cache only that mathematically identical suffix.
    for n,v in traces.items():
        events=v['events'];q=next((i for i,e in enumerate(events) if len(set(e['history']))==9),len(events))
        coalescence[n]=q;tail=[];error=None
        for i in range(q,len(events)):
            cmd,pos=command(events[i],frames[0])
            if cmd is None:
                error=dict(kind='EXCLUDED_INPUT',panel=n,position=i,positions=list(pos),before_free=i<firstfree[n]);break
            tail.append(cmd)
        suffix[n]=(tail,error)
    legal=[];tied=[];checked=0
    for fi,head0 in enumerate(frames):
        words={};err=None
        for n,row in rows.items():
            word=[]
            for i in range(coalescence[n]):
                cmd,pos=command(traces[n]['events'][i],head0)
                if cmd is None:
                    err=dict(kind='EXCLUDED_INPUT',panel=n,position=i,positions=list(pos),before_free=i<firstfree[n]);break
                word.append(cmd)
            if err:break
            tail,err=suffix[n]
            if err:break
            words[n]=word+tail
        if err is None:
            legal.append(fi)
            bad=[w for w in keep if (lambda a,s,e,b,t:words[a][s:e]!=words[b][t:t+e-s])(*windows[w])]
            if not bad:tied.append(fi)
            err=dict(kind='LEGAL',word_mismatches=bad,
                distinct_commands=len(set(c for row in words.values() for c in row)))
            if fi==frames.index(tuple(data['known_frame'])):
                physical_key(chart,head0,words,rows);checked+=1036
        assert err==r['results'][name]['records'][fi],(name,fi,err)
    assert legal==r['results'][name]['legal_frames'] and tied==r['results'][name]['tied_frames']
    if name!='actual':
        saved=json.loads((HERE/(name+'_candidate.json')).read_bytes())
        physical_key(chart,saved['frame'],saved['words'],rows);checked+=1036
    receipts[name]=dict(frames=4320,legal=len(legal),tied=len(tied),
        first_frame_independent_positions=coalescence,
        full_forward_reverse_cells=checked,
        failures_before_free=sum(e.get('before_free',False) for e in r['results'][name]['records']),
        free_filler_permutations=math.factorial(len(free)))
out=dict(result_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
    checker_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    receipts=receipts,status='PASS')
(HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
