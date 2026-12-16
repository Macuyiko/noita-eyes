import collections,hashlib,itertools,json,random,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
SPECS=[('E2',39,'E2',74,32),('E4',57,'E5',58,33),('E4',68,'W4',71,34)]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def cuts(trace):
    out=[0]
    for r in range(1,len(trace)):
        if not(set(trace[:r])&set(trace[r:])):out.append(r)
    return out

def rref(rows,width,p):
    rows=[[x%p for x in row] for row in rows if any(x%p for x in row)];pivot=[];at=0
    for col in range(width):
        candidate=next((i for i in range(at,len(rows)) if rows[i][col]),None)
        if candidate is None:continue
        rows[at],rows[candidate]=rows[candidate],rows[at]
        scale=pow(rows[at][col],-1,p);rows[at]=[(x*scale)%p for x in rows[at]]
        for i in range(len(rows)):
            if i!=at and rows[i][col]:
                v=rows[i][col];rows[i]=[(a-v*b)%p for a,b in zip(rows[i],rows[at])]
        pivot.append(col);at+=1
        if at==len(rows):break
    return rows[:at],pivot

def analyze(traces,choice,n):
    edges=[];variables=0
    for trace,cut in zip(traces,choice):
        left=variables;variables+=1;right=variables if cut else left
        if cut:variables+=1
        for j,(a,b) in enumerate(trace):edges.append((a,b,right if cut and j>=cut else left))
    adjacency=[[] for _ in range(n)]
    for a,b,k in edges:adjacency[a].append((b,k,1));adjacency[b].append((a,k,-1))
    forms=[None]*n;components=[]
    for root in range(n):
        if forms[root] is not None:continue
        forms[root]=[0]*variables;todo=[root];component=[]
        while todo:
            a=todo.pop();component.append(a)
            for b,k,sign in adjacency[a]:
                if forms[b] is None:
                    forms[b]=forms[a][:];forms[b][k]=(forms[b][k]+sign)%n;todo.append(b)
        components.append(sorted(component))
    cycles=[]
    for a,b,k in edges:
        row=[(x-y)%n for x,y in zip(forms[a],forms[b])];row[k]=(row[k]+1)%n;cycles.append(row)
    reduced,pivots=rref(cycles,variables,n)
    def reduce(v):
        v=v[:]
        for row,k in zip(reduced,pivots):
            if v[k]:
                scale=v[k];v=[(a-scale*b)%n for a,b in zip(v,row)]
        return tuple(v)
    for component in components:
        seen={}
        for label in component:
            signature=reduce(forms[label])
            if signature in seen:return {'status':'REJECT_FORCED_COLLISION','pair':[seen[signature],label],'offset_variables':variables,'cycle_rank':len(pivots)}
            seen[signature]=label
    return {'status':'UNKNOWN','offset_variables':variables,'cycle_rank':len(pivots)}

def brute(traces,choice,n):
    for q in itertools.permutations(range(n)):
        good=True
        for trace,cut in zip(traces,choice):
            segments=[trace] if not cut else [trace[:cut],trace[cut:]]
            if any(len({(q[b]-q[a])%n for a,b in seg})>1 for seg in segments):good=False;break
        if good:return True
    return False

def main():
    assert analyze([[(0,0),(0,1)]],[0],5)['status']=='REJECT_FORCED_COLLISION'
    tiny=[];rng=random.Random(331000)
    for i in range(32):
        traces=[[(rng.randrange(5),rng.randrange(5)) for _ in range(4)] for _ in range(2)]
        decisions=[]
        for choice in itertools.product(*(cuts(t) for t in traces)):
            got=analyze(traces,choice,5);sat=brute(traces,choice,5)
            assert not sat or got['status']=='UNKNOWN';decisions.append({'cuts':choice,'brute_sat':sat,'decision':got})
        tiny.append({'traces':traces,'cases':decisions})
    known=[]
    for i in range(12):
        rng=random.Random(331001+i);q=list(range(83));rng.shuffle(q);inv=[q.index(v) for v in range(83)];traces=[];changes=[7,13,19]
        for L,cut in zip((32,33,34),changes):
            x,y=rng.randrange(83),rng.randrange(83);trace=[(inv[x],inv[y])]
            for j in range(1,L):
                a=rng.randrange(1,83);b=(a%82)+1 if j==cut else a
                x=(x+a)%83;y=(y+b)%83;trace.append((inv[x],inv[y]))
            traces.append(trace)
        assert all(c in cuts(t) for c,t in zip(changes,traces))
        assert analyze(traces,changes,83)['status']=='UNKNOWN'
        known.append({'q':q,'key_sha256':digest(q),'traces':traces,'cuts':changes})
    path=ROOT/'data/corpus.json';corpus=json.loads(path.read_text(encoding='utf-8'));raw=corpus['full'];assert sum(map(len,raw.values()))==1036
    traces=[list(zip(raw[a][s:s+L],raw[b][t:t+L])) for a,s,b,t,L in SPECS]
    choices=[cuts(t) for t in traces];results=[];began=time.monotonic();complete=True
    for choice in itertools.product(*choices):
        if time.monotonic()-began>60:complete=False;break
        results.append({'cuts':choice,**analyze(traces,choice,83)})
    controls=[]
    if complete:
        for i in range(16):
            key=list(range(83));random.Random(331101+i).shuffle(key)
            mapped=[[(key[a],key[b]) for a,b in trace] for trace in traces]
            assert [cuts(t) for t in mapped]==choices
            outcomes=[analyze(mapped,r['cuts'],83)['status'] for r in results]
            assert outcomes==[r['status'] for r in results]
            controls.append({'key':key,'key_sha256':digest(key),'status_counts':dict(collections.Counter(outcomes))})
    report={'corpus_sha256':sha(path),'producer_sha256':sha(Path(__file__)),'plan_sha256':sha(HERE/'PLAN.md'),
            'specs':SPECS,'traces':traces,'cut_options':choices,'cases':results,'complete':complete,'seconds':time.monotonic()-began,
            'tiny':tiny,'known':known,'controls':controls,'status_counts':dict(collections.Counter(r['status'] for r in results))}
    (HERE/'result.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print('cut options',choices,'cases',len(results),'complete',complete,'statuses',report['status_counts'])

if __name__=='__main__':main()
