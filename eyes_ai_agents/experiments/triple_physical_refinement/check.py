"""Independent semantic/cut-chain audit; no producer imports or native solver."""
from collections import Counter
import gzip,hashlib,itertools,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
manifest=json.loads((HERE/'manifest.json').read_bytes())
for p,h in manifest.items():assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h,p
inputs=json.loads((HERE/'inputs.json').read_bytes());jobs=json.loads((HERE/'jobs.json').read_bytes())
assert [j['name'] for j in jobs]==['source0','actual','source1']
assert all(j['exit_code']==0 and not j['watchdog'] for j in jobs)
T=list(itertools.combinations(range(9),3));M=[sum(1<<c for c in t) for t in T];MI={m:i for i,m in enumerate(M)}
BAD={(0,1,2),(0,1,3),(0,3,4),(3,4,5)};allowed=[p for p in T if p not in BAD]
W=[('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)];KEEP=[0,2,3]

def board_paths(rows):
    traces={}
    for n,row in rows.items():
        board=[-1]+list(range(83));empty=0;a=[]
        for c in row:
            new=board.index(c);a.append((empty,new))
            board[empty],board[new]=board[new],board[empty];empty=new
        traces[n]=a
    return traces

def clauses(raw):
    lines=raw.decode().splitlines();hdr=lines.pop(0).split();assert hdr[:2]==['p','cnf']
    out=[]
    for line in lines:
        a=list(map(int,line.split()));assert a[-1]==0;out.append(a[:-1])
    assert len(out)==int(hdr[3]);return int(hdr[2]),out

def orbit(assignments,kind):
    cards=sorted({c for _,mask in assignments for c in range(9) if mask>>c&1})
    if kind=='S9':
        # Different enumeration: choose an image set, then permute it.
        renames=(dict(zip(cards,p)) for subset in itertools.combinations(range(9),len(cards)) for p in itertools.permutations(subset))
    else:
        assert kind=='S3xS6'
        # Inverse maps enumerate the same full subgroup independently.
        renames=(dict(zip(a+b,range(9))) for a in itertools.permutations(range(3)) for b in itertools.permutations(range(3,9)))
    out=set()
    for p in renames:
        out.add(tuple(-(1+84*t+MI[sum(1<<p[c] for c in cards if mask>>c&1)]) for t,mask in assignments))
    return out

def positions(chart,events,start,end):
    groups=[list(range(9))]
    for i in range(start,end):
        selected=set(T[MI[chart[events[i][1]]]])
        groups=[[c for c in g if c in selected] for g in groups if set(g)&selected]+[
            [c for c in g if c not in selected] for g in groups if set(g)-selected]
    target=set(T[MI[chart[events[end][1]]]]);answers=set()
    for pos in T:
        offset=0;valid=True
        for g in groups:
            if sum(offset<=v<offset+len(g) for v in pos)!=len(set(g)&target):valid=False;break
            offset+=len(g)
        if valid and pos not in BAD:answers.add(pos)
    return answers

def true_assignment(chart,actions,top):
    # Independently allocate the documented first matrix, bit rows, generator
    # rows, selectors, and the sequential-prefix auxiliaries of the frozen CNF.
    val=[False]*(top+1);q=[[1+84*t+i for i in range(84)] for t in range(84)]
    for t,m in enumerate(chart):val[q[t][MI[m]]]=True
    for t,m in enumerate(chart):
        for c in range(9):val[7057+9*t+c]=bool(m>>c&1)
    generators=[]
    for j,p in enumerate(actions[:3]):
        g=[[7813+81*j+9*a+b for b in range(9)] for a in range(9)];generators.append(g)
        for a in range(9):val[g[a][p[a]]]=True
    for i in range(4):val[8056+i]=i!=1
    pointer=8060
    rows=q+[[q[t][i] for t in range(84)] for i in range(84)]
    for g in generators:rows+=g+[[g[a][b] for a in range(9)] for b in range(9)]
    for row in rows:
        for i in range(len(row)-1):val[pointer]=any(val[v] for v in row[:i+1]);pointer+=1
    assert pointer==top+1
    return val

summary={}
for name,data in inputs['datasets'].items():
    result=json.loads((HERE/(name+'_result.json')).read_bytes());rows=data['full'];traces=board_paths(rows)
    assert sum(map(len,rows.values()))==1036 and len(result['iterations'])<=32
    raw=gzip.decompress((HERE/(name+'_base.cnf.gz')).read_bytes())
    assert hashlib.sha256(raw).hexdigest()==result['base_sha256']
    top,base=clauses(raw);assert top==result['variables'] and len(base)==result['base_clauses']
    maps=[]
    for a,s,e,b,t in W:
        pairs=[pair for k in range(e-s) for pair in zip(traces[a][s+k],traces[b][t+k])]
        q=dict(pairs);assert all(q[x]==y for x,y in pairs) and len(set(q.values()))==len(q);maps.append(q)
    active={0}
    for w in KEEP:
        for x,y in maps[w].items():active.update([x,y])
    free=set(range(84))-active;assert sorted(free)==result['free_tokens']
    seedassign=result['seed_assignments']
    assert seedassign==sorted(seedassign) or len({a[0] for a in seedassign})<5
    expected=[[traces['E1'][45+i][1],m] for i,m in enumerate(inputs['pattern'])]
    assert sorted(seedassign)==sorted(expected)
    accumulated=[list(c) for c in orbit(seedassign,result['seed_orbit'])]
    assert len(accumulated)==result['seed_clauses']
    # The universal five-event pattern forces forbidden034 for any card names.
    fake=list(range(84));fake_masks=inputs['pattern']
    event=[(0,i) for i in range(5)]
    assert not positions(fake_masks,event,0,4)
    truth=None
    if 'truth' in data:
        truth=true_assignment(data['truth']['chart'],data['truth']['actions'],top)
        assert all(any(truth[abs(v)]==(v>0) for v in c) for c in base+accumulated)
    cuts_count=0;models=0;kind_counts=Counter();scopes=Counter()
    for rec in result['iterations']:
        if rec['native_status']!='SAT':continue
        p=HERE/rec['model'];assert hashlib.sha256(p.read_bytes()).hexdigest()==rec['model_sha256']
        model=json.loads(p.read_bytes());chart=model['chart'];actions=model['actions'];signed=set(model['signed_model'])
        assert sorted(chart)==sorted(M) and chart[0]==7 and actions[-1]==data['last']
        assert len(signed)==top and all((v in signed)!=(-v in signed) for v in range(1,top+1))
        assert all(any(v in signed for v in c) for c in base+accumulated)
        assert all(1+84*t+MI[m] in signed for t,m in enumerate(chart))
        for w in KEEP:
            assert sorted(actions[w])==list(range(9))
            assert all(sum(1<<actions[w][c] for c in T[MI[chart[x]]])==chart[y] for x,y in maps[w].items())
        models+=1
        if 'certificate' not in rec:
            raise AssertionError('Physical-key/frame outcome requires literal replay extension before claim')
        cert=rec['certificate'];segments=cert['segments'];required={};sets=[]
        for n,start,end in segments:
            assert 0<=start<=end<len(rows[n])
            if cert['scope']=='active':assert all(t not in free for _,t in traces[n][start:end+1])
            for _,t in traces[n][start:end+1]:required[t]=chart[t]
            sets.append(positions(chart,traces[n],start,end))
        assert sorted(required.items())==list(map(tuple,cert['assignments']))
        if cert['kind']=='MOVE':assert len(sets)==1 and not sets[0]
        else:
            assert cert['kind']=='TIE' and len(sets)==2 and not sets[0]&sets[1]
            a,s,e,b,t=W[cert['word']];k=cert['offset']
            assert cert['word'] in KEEP and segments[0][0]==a and segments[0][2]==s+k
            assert segments[1][0]==b and segments[1][2]==t+k and k<e-s
        rawcut=gzip.decompress((HERE/rec['cut_file']).read_bytes())
        assert hashlib.sha256(rawcut).hexdigest()==rec['cut_sha256']
        maxvar,cut=clauses(rawcut);assert maxvar==7056 and len(cut)==rec['cut_clauses']
        assert set(map(tuple,cut))==orbit(cert['assignments'],rec['cut_group'])
        assert any(all(v not in signed for v in c) for c in cut)
        if truth is not None:assert all(any(truth[abs(v)]==(v>0) for v in c) for c in cut)
        accumulated+=cut;cuts_count+=len(cut);kind_counts[cert['kind']]+=1;scopes[cert['scope']]+=1
    log=(HERE/(name+'.log')).read_text(encoding='utf-8')
    assert 'SOLVE '+name in log and 'FINISHED '+name in log
    assert 'confl' in log.lower(),'native search not evidenced'
    summary[name]=dict(status=result['status'],elapsed=result['elapsed'],proposals=models,
        learned_clauses=cuts_count,seed_clauses=result['seed_clauses'],cut_kinds=dict(kind_counts),
        cut_scopes=dict(scopes),source_truth_retained=truth is not None,
        result_sha256=hashlib.sha256((HERE/(name+'_result.json')).read_bytes()).hexdigest())
out=dict(checker_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),summary=summary,
    all_inputs_exposed=True,native_exclusions_certified=False,status='PASS')
(HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
