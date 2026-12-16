"""Streamed independent attachment audit and literal physical key checks."""
from collections import Counter
from functools import lru_cache
import ast,gzip,hashlib,itertools,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
manifest=json.loads((HERE/'manifest.json').read_bytes())
for p,h in manifest.items():assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h,p
data=json.loads((HERE/'inputs.json').read_bytes())['datasets']
assert data['actual']['full']==json.loads((ROOT/'data/corpus.json').read_bytes())['full']
assert sum(map(len,data['actual']['full'].values()))==1036
jobs=json.loads((HERE/'jobs.json').read_bytes());assert [j['name'] for j in jobs]==['source0','actual','source1']
assert all(j['exit_code']==0 and not j['watchdog'] for j in jobs)
helper_hashes={}
def audited_function(path,name):
    raw=(ROOT/path).read_bytes();helper_hashes[path]=hashlib.sha256(raw).hexdigest()
    tree=ast.parse(raw);node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==name)
    scope={'itertools':itertools,'MI':{sum(1<<c for c in t):i for i,t in enumerate(itertools.combinations(range(9),3))}}
    exec(compile(ast.Module(body=[node],type_ignores=[]),path,'exec'),scope)
    return scope[name]
spec=audited_function('experiments/triple_window_kernel/check.py','spec')(9,4)
true_assignment=audited_function('experiments/triple_physical_refinement/check.py','true_assignment')
assert len(spec['clauses'])==2410
local=spec['clauses'][810:];assert len(local)==1600
T=list(itertools.combinations(range(9),3));M=[sum(1<<c for c in t) for t in T]
BAD={(0,1,2),(0,1,3),(0,3,4),(3,4,5)};allowed=[p for p in T if p not in BAD]
W=[('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)];KEEP=[0,2,3]

def symbolic(rows):
    paths={}
    for n,row in rows.items():
        board=[-1]+list(range(83));empty=0;a=[]
        for c in row:
            target=board.index(c);a.append((empty,target));board[empty],board[target]=board[target],board[empty];empty=target
        paths[n]=a
    return paths

def board_from(chart):
    board=[None]*84
    for token,mask in enumerate(chart):board[M.index(mask)]=token-1
    return board

def replay(chart,head0,words,rows):
    for n,row in rows.items():
        initial=board_from(chart);board=initial[:];head=list(head0);out=[]
        for command in words[n]:
            pos=allowed[command];old=T.index(tuple(sorted(head[:3])))
            head=[head[i] for i in pos]+[head[i] for i in range(9) if i not in pos]
            target=T.index(tuple(sorted(head[:3])));out.append(board[target]);board[old],board[target]=board[target],board[old]
        assert out==row
        for command in reversed(words[n]):
            pos=allowed[command];order=list(pos)+[i for i in range(9) if i not in pos];previous=[None]*9
            for j,i in enumerate(order):previous[i]=head[j]
            old=T.index(tuple(sorted(previous[:3])));new=T.index(tuple(sorted(head[:3])))
            board[old],board[new]=board[new],board[old];head=previous
        assert board==initial and head==list(head0)

def frame_check(chart,rows):
    events={}
    for n,row in rows.items():
        board=board_from(chart);path=[]
        for c in row:
            target=board.index(c);blank=board.index(-1);path.append((T[blank],T[target]))
            board[blank],board[target]=board[target],board[blank]
        events[n]=path
    @lru_cache(None)
    def hop(head,target):
        pos=tuple(i for i,c in enumerate(head) if c in target)
        if pos in BAD:return None,None
        return tuple(c for c in head if c in target)+tuple(c for c in head if c not in target),allowed.index(pos)
    count=0
    for f in itertools.permutations(range(3)):
        for tail in itertools.permutations(range(3,9)):
            count+=1;initial=f+tail;words={};error=False
            for n,path in events.items():
                head=initial;word=[]
                for blank,target in path:
                    assert tuple(sorted(head[:3]))==blank
                    head,command=hop(head,target)
                    if head is None:error=True;break
                    word.append(command)
                if error:break
                words[n]=word
            if error:continue
            if any(words[a][s:e]!=words[b][t:t+e-s] for w in KEEP for a,s,e,b,t in [W[w]]):continue
            replay(chart,initial,words,rows)
            return dict(status='PHYSICAL_KEY',initial_head=list(initial),words=words,frames_tried=count,
                distinct_commands=len(set(c for word in words.values() for c in word)))
    return dict(status='UNRESOLVED_FRAME_COUPLING',frames_tried=count)

summary={}
for name in ['source0','actual','source1']:
    inp=data[name];result=json.loads((HERE/(name+'_result.json')).read_bytes());rows=inp['full'];traces=symbolic(rows)
    old=json.loads((ROOT/f'experiments/triple_physical_refinement/{name}_result.json').read_bytes())
    base=gzip.decompress((HERE/(name+'_base.cnf.gz')).read_bytes())
    assert hashlib.sha256(base).hexdigest()==result['base_sha256']==old['base_sha256']
    base_lines=base.splitlines();bh=base_lines.pop(0).split();bt=int(bh[2]);bc=int(bh[3])
    assert bt==result['base_top'] and bc==result['base_clauses']
    expected=[]
    for n,path in traces.items():
        for start in range(len(path)-4):expected.append(dict(panel=n,start=start,tokens=[t for _,t in path[start:start+5]],start_variable=bt+126*len(expected)+1))
    assert expected==result['windows'] and len(expected)==1000
    assert result['variables']==bt+126000 and result['clauses']==bc+1600000
    truth=None
    if 'truth' in inp:
        supplied=inp['truth'];chart=supplied['chart'];truth=true_assignment(chart,supplied['actions'],bt)
        truth.extend([False]*126000);rename={int(k):v for k,v in supplied['rename'].items()};heads={};truewords={}
        for n,path in traces.items():
            h=[rename[c] for c in range(9)];history=[];word=[]
            for old,target in path:
                history.append(h[:]);selected=set(T[M.index(chart[target])]);pos=tuple(i for i,c in enumerate(h) if c in selected)
                assert pos not in BAD;word.append(allowed.index(pos));h=[c for c in h if c in selected]+[c for c in h if c not in selected]
            heads[n]=history;truewords[n]=word
        for a,s,e,b,t in [W[w] for w in KEEP]:assert truewords[a][s:e]==truewords[b][t:t+e-s]
        replay(chart,[rename[c] for c in range(9)],truewords,rows)
        for wi,window in enumerate(expected):
            top=bt+126*wi;head=heads[window['panel']][window['start']+4];tokens=window['tokens']
            for pos,card in enumerate(head):
                truth[top+(spec['y'][pos][card]-45)]=True
                for k,token in enumerate(tokens[:-1]):truth[top+spec['score'][pos][k]-45]=bool(chart[token]>>card&1)
                truth[top+spec['v'][pos]-45]=bool(chart[tokens[-1]]>>card&1)
    native=None;chart=None
    if result['status']=='SAT_LOCAL_GEOMETRY':
        p=HERE/(name+'_model.json');assert hashlib.sha256(p.read_bytes()).hexdigest()==result['model_sha256']
        saved=json.loads(p.read_bytes());signed=set(saved['signed_model']);native=[False]+[i in signed for i in range(1,result['variables']+1)]
        assert len(signed)==result['variables'] and all(v in signed for v in result['assumptions'])
        chart=saved['chart'];assert sorted(chart)==sorted(M) and chart[0]==7
        assert all(1+84*t+M.index(mask) in signed for t,mask in enumerate(chart))
    def check_values(clause):
        for values in [truth,native]:
            if values is not None:assert any(values[abs(v)]==(v>0) for v in clause)
    digest=hashlib.sha256()
    with gzip.open(HERE/(name+'.cnf.gz'),'rb') as stream:
        header=stream.readline();digest.update(header)
        assert header==f"p cnf {result['variables']} {result['clauses']}\n".encode()
        for original in base_lines:
            line=stream.readline();digest.update(line);assert line.rstrip(b'\r\n')==original
            clause=list(map(int,line.split()));assert clause.pop()==0;check_values(clause)
        for wi,window in enumerate(expected):
            top=bt+126*wi;tokens=window['tokens']
            def mapped(v):
                a=abs(v)
                g=7057+9*tokens[(a-1)//9]+(a-1)%9 if a<=45 else top+a-45
                return g if v>0 else -g
            expected_counter=Counter(tuple(sorted(mapped(v) for v in c)) for c in local)
            actual_counter=Counter()
            for _ in range(1600):
                line=stream.readline();digest.update(line);clause=list(map(int,line.split()));assert clause.pop()==0
                assert all(1<=abs(v)<=result['variables'] for v in clause)
                check_values(clause);actual_counter[tuple(sorted(clause))]+=1
            assert actual_counter==expected_counter,(name,wi)
        assert not stream.read(1)
    assert digest.hexdigest()==result['formula_sha256']
    physical=None
    if native is not None:
        physical=frame_check(chart,rows);assert physical==result['physical']
    log=(HERE/(name+'.log')).read_text(encoding='utf-8');assert 'SOLVE '+name in log and 'FINISHED '+name in log
    logged_conflicts=list(map(int,re.findall(r'\[solve\].*?confl: (\d+)',log)))
    assert logged_conflicts and logged_conflicts[-1]>0
    summary[name]=dict(status=result['status'],native_seconds=result['native_seconds'],
        compile_seconds=result['compile_seconds'],variables=result['variables'],clauses=result['clauses'],
        attachments=1000,source_full_assignment_retained=truth is not None,
        physical_status=None if physical is None else physical['status'],native_logged_conflicts=logged_conflicts[-1],
        result_sha256=hashlib.sha256((HERE/(name+'_result.json')).read_bytes()).hexdigest())
    print('AUDITED',name,summary[name]['status'],flush=True)
out=dict(checker_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),helper_hashes=helper_hashes,
    summary=summary,native_exclusions_certified=False,status='PASS')
(HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
