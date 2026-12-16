import itertools
from functools import lru_cache
T=list(itertools.combinations(range(9),3));M=[sum(1<<c for c in t) for t in T]
MI={m:i for i,m in enumerate(M)}
BAD={(0,1,2),(0,1,3),(0,3,4),(3,4,5)}
ALLOWED=[p for p in T if p not in BAD];CMD={p:i for i,p in enumerate(ALLOWED)}
W=[('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)]
KEEP=[0,2,3]

def paths(rows):
    out={}
    for n,row in rows.items():
        loc=list(range(1,84));blank=0;a=[]
        for c in row:
            target=loc[c];a.append((blank,target));loc[c],blank=blank,target
        out[n]=a
    return out

def maps_from(paths):
    maps=[]
    for a,s,e,b,t in W:
        pairs=[pair for k in range(e-s) for pair in zip(paths[a][s+k],paths[b][t+k])]
        q=dict(pairs);assert all(q[x]==y for x,y in pairs) and len(set(q.values()))==len(q)
        maps.append(q)
    return maps

def possible(chart,events,start,end):
    blocks=[set(range(9))]
    for i in range(start,end):
        chosen={c for c in range(9) if chart[events[i][1]]>>c&1}
        blocks=[b&chosen for b in blocks if b&chosen]+[b-chosen for b in blocks if b-chosen]
    chosen={c for c in range(9) if chart[events[end][1]]>>c&1};options=[()];offset=0
    for b in blocks:
        options=[a+p for a in options for p in itertools.combinations(range(offset,offset+len(b)),len(b&chosen))]
        offset+=len(b)
    return set(options)-BAD

def scan(chart,traces,free):
    positions={};begins={}
    for n,events in traces.items():
        start=0
        for i,(_,token) in enumerate(events):
            if token in free:
                start=i+1;continue
            positions[n,i]=possible(chart,events,start,i);begins[n,i]=start
            if not positions[n,i]:
                for s in range(i,start-1,-1):
                    if not possible(chart,events,s,i):start=s;break
                return dict(kind='MOVE',segments=[[n,start,i]],scope='active' if free else 'full')
    for w in KEEP:
        a,s,e,b,t=W[w]
        for k in range(e-s):
            x=(a,s+k);y=(b,t+k)
            if x not in positions or y not in positions:continue
            if positions[x]&positions[y]:continue
            ax=begins[x];by=begins[y]
            for start in range(x[1],ax-1,-1):
                if not possible(chart,traces[a],start,x[1])&possible(chart,traces[b],by,y[1]):ax=start;break
            for start in range(y[1],by-1,-1):
                if not possible(chart,traces[a],ax,x[1])&possible(chart,traces[b],start,y[1]):by=start;break
            return dict(kind='TIE',word=w,offset=k,segments=[[a,ax,x[1]],[b,by,y[1]]],scope='active' if free else 'full')
    return None

def assignment_cut(chart,traces,certificate):
    required={}
    for n,start,end in certificate['segments']:
        for _,token in traces[n][start:end+1]:required[token]=chart[token]
    certificate['assignments']=sorted(required.items())
    return orbit(certificate['assignments'])

def orbit(assignments):
    used=sorted({c for _,mask in assignments for c in range(9) if mask>>c&1})
    count=1
    for i in range(len(used)):count*=9-i
    if count<=15120:
        renames=(dict(zip(used,img)) for img in itertools.permutations(range(9),len(used)));kind='S9'
    else:
        renames=(dict(enumerate(a+b)) for a in itertools.permutations(range(3)) for b in itertools.permutations(range(3,9)));kind='S3xS6'
    cuts=set()
    for rename in renames:
        cuts.add(tuple(-(1+84*token+MI[sum(1<<rename[c] for c in used if mask>>c&1)]) for token,mask in assignments))
    return sorted(cuts),kind

def validate_chart(chart,actions,maps):
    assert sorted(chart)==sorted(M) and chart[0]==7
    for w in KEEP:
        p=actions[w];assert sorted(p)==list(range(9))
        assert all(sum(1<<p[c] for c in range(9) if chart[x]>>c&1)==chart[y] for x,y in maps[w].items())

def frames(chart,rows,traces):
    @lru_cache(None)
    def step(head,mask):
        p=tuple(i for i,c in enumerate(head) if mask>>c&1)
        return (tuple(c for c in head if mask>>c&1)+tuple(c for c in head if not mask>>c&1),CMD[p]) if p in CMD else (None,None)
    count=0
    for f in itertools.permutations(range(3)):
        for t in itertools.permutations(range(3,9)):
            count+=1;initial=f+t;words={};bad=False
            for n,row in rows.items():
                head=initial;word=[]
                for old,target in traces[n]:
                    assert sum(1<<c for c in head[:3])==chart[old]
                    head,command=step(head,chart[target])
                    if head is None:bad=True;break
                    word.append(command)
                if bad:break
                words[n]=word
            if bad:continue
            if any(words[a][s:e]!=words[b][t:t+e-s] for w in KEEP for a,s,e,b,t in [W[w]]):continue
            return dict(status='PHYSICAL_KEY',initial_head=list(initial),words=words,frames_tried=count,
                distinct_commands=len({c for word in words.values() for c in word}))
    return dict(status='UNRESOLVED_FRAME_COUPLING',frames_tried=count)
