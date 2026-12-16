"""Independent prefix/formula identity and direct command-bit equality audit."""
import ast,gzip,hashlib,itertools,json,re
from functools import lru_cache
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OLD=ROOT/'experiments/triple_static_windows'
manifest=json.loads((HERE/'manifest.json').read_bytes())
for p,h in manifest.items():assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h,p
data=json.loads((HERE/'inputs.json').read_bytes())['datasets']
assert data['actual']['full']==json.loads((ROOT/'data/corpus.json').read_bytes())['full']
assert sum(map(len,data['actual']['full'].values()))==1036
jobs=json.loads((HERE/'jobs.json').read_bytes());assert [j['name'] for j in jobs]==['source0','actual','source1']
assert all(j['exit_code']==0 and not j['watchdog'] for j in jobs)
T=list(itertools.combinations(range(9),3));M=[sum(1<<c for c in t) for t in T]
BAD={(0,1,2),(0,1,3),(0,3,4),(3,4,5)};allowed=[p for p in T if p not in BAD]
W=[('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)];KEEP=[0,2,3]
scope=dict(itertools=itertools,lru_cache=lru_cache,T=T,M=M,BAD=BAD,allowed=allowed,W=W,KEEP=KEEP)
tree=ast.parse((OLD/'check.py').read_bytes())
for fname in ['board_from','replay','frame_check']:
    node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==fname)
    exec(compile(ast.Module(body=[node],type_ignores=[]),'pinned_literal_physical_auditor','exec'),scope)
sources=json.loads((ROOT/'experiments/moving_triple_blank/sources.json').read_bytes());summary={}
for name in ['source0','actual','source1']:
    inp=data[name];rows=inp['full'];old=json.loads((OLD/(name+'_result.json')).read_bytes())
    result=json.loads((HERE/(name+'_result.json')).read_bytes());assert result['variables']==old['variables']
    assert result['base_formula_sha256']==old['formula_sha256'] and result['clauses']==old['clauses']+1440
    lookup={};offset=0
    for n,row in rows.items():
        for i in range(4,len(row)):
            # Independently derive the selection variable offset from the
            # final nine auxiliaries of each126-variable window block.
            wi=offset+i-4;lookup[n,i]=[old['base_top']+126*wi+118+j for j in range(9)]
        offset+=len(row)-4
    assert offset==1000
    pairs=[];new=[]
    for wi in KEEP:
        a,s,e,b,t=W[wi]
        for k in range(e-s):
            x,y=lookup[a,s+k],lookup[b,t+k]
            pairs.append(dict(word=wi,left=[a,s+k],right=[b,t+k],left_vars=x,right_vars=y))
            for bit in range(9):new.extend([[-x[bit],y[bit]],[x[bit],-y[bit]]])
    assert len(pairs)==80 and len(new)==1440 and pairs==result['pairs'] and new==result['new_clauses']
    truth_values={};source_cells=0
    if 'truth' in inp:
        supplied=inp['truth'];chart=supplied['chart'];rename={int(k):v for k,v in supplied['rename'].items()}
        source=sources[int(name[-1])];assert source['panels']==rows
        for n,row in rows.items():
            board=scope['board_from'](chart);head=[rename[c] for c in range(9)]
            for i,c in enumerate(row):
                target=board.index(c);blank=board.index(-1);chosen=set(T[target])
                pos=tuple(p for p,card in enumerate(head) if card in chosen)
                assert pos in allowed and pos==allowed[source['inputs'][n][i]]
                if i>=4:truth_values.update({v:p in pos for p,v in enumerate(lookup[n,i])})
                head=[card for card in head if card in chosen]+[card for card in head if card not in chosen]
                board[blank],board[target]=board[target],board[blank];source_cells+=1
        assert all(any(truth_values[abs(v)]==(v>0) for v in c) for c in new)
        assert result['source_true_inputs_retained']
    native=None;model=None
    if result['status']=='SAT_LOCAL_SELECTOR_MODEL':
        p=HERE/(name+'_model.json');assert hashlib.sha256(p.read_bytes()).hexdigest()==result['model_sha256']
        model=json.loads(p.read_bytes());signed=set(model['signed_model'])
        assert len(signed)==result['variables'] and all(v in signed for v in result['assumptions'])
        native=lambda clause:any(v in signed for v in clause)
        assert all(native(c) for c in new)
    digest=hashlib.sha256();old_digest=hashlib.sha256()
    with gzip.open(OLD/(name+'.cnf.gz'),'rb') as oldstream,gzip.open(HERE/(name+'.cnf.gz'),'rb') as current:
        h=oldstream.readline();old_digest.update(h);header=current.readline();digest.update(header)
        assert header==f"p cnf {result['variables']} {result['clauses']}\n".encode()
        count=0
        for line in oldstream:
            old_digest.update(line);got=current.readline();digest.update(got);assert got==line;count+=1
            if native is not None:assert native(list(map(int,line.split()))[:-1])
        assert count==old['clauses']
        for clause in new:
            line=current.readline();digest.update(line);assert list(map(int,line.split()))==clause+[0]
        assert not current.read(1)
    assert old_digest.hexdigest()==old['formula_sha256'] and digest.hexdigest()==result['formula_sha256']
    physical=None
    if model is not None:
        chart=model['chart'];assert sorted(chart)==sorted(M) and chart[0]==7
        assert all(1+84*t+M.index(mask) in signed for t,mask in enumerate(chart))
        physical=scope['frame_check'](chart,rows);assert physical==result['physical']
    log=(HERE/(name+'.log')).read_text(encoding='utf-8');assert 'SOLVE '+name in log and 'FINISHED '+name in log
    conflicts=list(map(int,re.findall(r'\[solve\].*?confl: (\d+)',log)));assert conflicts and conflicts[-1]>0
    summary[name]=dict(status=result['status'],native_seconds=result['native_seconds'],bit_equalities=720,
        new_clauses=1440,old_formula_exactly_preserved=True,source_cells_checked=source_cells,
        native_logged_conflicts=conflicts[-1],physical=None if physical is None else physical['status'],
        result_sha256=hashlib.sha256((HERE/(name+'_result.json')).read_bytes()).hexdigest())
    print('AUDITED',name,summary[name]['status'],flush=True)
out=dict(checker_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),summary=summary,
    source_base_retention_inherited_from_pinned_N769_audit=True,native_exclusions_certified=False,status='PASS')
(HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
