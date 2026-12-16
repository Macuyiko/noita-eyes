import gzip
import hashlib
import itertools
import json
from pathlib import Path
import regenerate
from pysat.solvers import Solver

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
WINDOWS=[('E2',40,71,'E2',75),('E4',69,102,'W4',72),('E1',34,50,'W1',34)]


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def allowed(n):
    forbidden={tuple(range(k))+tuple(range(3,6-k)) for k in range(4) if 3-k<=n-3}
    return [p for p in itertools.combinations(range(n),3) if p not in forbidden]


def replay(chart,rows,frame,n,legal):
    initial={7:-1,**{mask:c for c,mask in enumerate(chart[1:])}};words={};histories={}
    for panel,row in rows.items():
        board=initial.copy();head=list(frame);hole=7;word=[];history=[head[:]]
        for c in row:
            target=next(mask for mask,tile in board.items() if tile==c);p=tuple(i for i,card in enumerate(head) if target>>card&1)
            if p==(0,1,2) or (legal and p not in allowed(n)):return None
            head=[head[i] for i in list(p)+[i for i in range(n) if i not in p]]
            board[hole]=c;board[target]=-1;hole=target;word.append(p);history.append(head[:])
        # Verify reversible state path and ciphertext-independent forward path.
        finalboard=board.copy();finalhead=head[:]
        for p,c in zip(reversed(word),reversed(row)):
            order=list(p)+[i for i in range(n) if i not in p];prior=[None]*n
            for i,j in enumerate(order):prior[j]=head[i]
            oldhole=sum(1<<card for card in prior[:3]);assert board[hole]==-1 and board[oldhole]==c
            board[hole]=c;board[oldhole]=-1;head=prior;hole=oldhole
        assert board==initial and head==list(frame) and hole==7
        for p,c in zip(word,row):
            head=[head[i] for i in list(p)+[i for i in range(n) if i not in p]];target=sum(1<<card for card in head[:3]);assert board[target]==c
            board[hole]=c;board[target]=-1;hole=target
        assert board==finalboard and head==finalhead;words[panel]=word;histories[panel]=history
    return {'words':words,'heads':histories}


def small_semantic(case,unknown=False):
    frames=[a+b for a in itertools.permutations(range(3)) for b in itertools.permutations(range(3,5))]
    for frame in frames:
        decoded=replay(case['chart'],case['rows'],frame,5,case['legal'])
        if decoded is None:continue
        h=decoded['heads'];words=decoded['words']
        if words['A'][5:11]!=words['B'][5:11]:continue
        if unknown or [case['last'][c] for c in h['A'][5]]==h['B'][5]:return True
    return False


def primary(m,values,last,n):
    signed=set(values);masks=[sum(1<<c for c in t) for t in itertools.combinations(range(n),3)];count=len(masks);chart=[]
    for x in range(count):
        choices=[i for i in range(count) if 1+x*count+i in signed];assert len(choices)==1;chart.append(masks[choices[0]])
    head=[None]*n
    for c,row in enumerate(m['positions']):
        choices=[i for i,v in enumerate(row) if v in signed];assert len(choices)==1;head[choices[0]]=c
    assert sorted(head)==list(range(n)) and set(head[:3])=={0,1,2} and chart[0]==7 and len(set(chart))==count
    actions=[]
    for j in range(len(m['maps'])-1):
        p=[]
        for a in range(n):
            choices=[b for b in range(n) if 1+count*count+count*n+j*n*n+a*n+b in signed];assert len(choices)==1;p.append(choices[0])
        assert sorted(p)==list(range(n));actions.append(p)
    actions.append(last);return chart,actions,head


def check_full(m,values,last,rows,windows,n=9,legal=True):
    signed=set(values);assert len(values)==m['top'] and {abs(v) for v in values}==set(range(1,m['top']+1))
    assert all(any(lit in signed for lit in c) for c in m['clauses'])
    chart,actions,head=primary(m,values,last,n);decoded=replay(chart,rows,head,n,legal);assert decoded is not None
    for j,(a,s,e,b,t) in enumerate(windows):
        assert decoded['words'][a][s:e]==decoded['words'][b][t:t+e-s]
        assert [actions[j][c] for c in decoded['heads'][a][s]]==decoded['heads'][b][t]
    for panel,history in decoded['heads'].items():
        for t,h in enumerate(history):
            positions={c:i for i,c in enumerate(h)}
            for r,(a,b) in zip(m['states'][panel][t],m['pairs']):assert (r in signed)==(positions[a]<positions[b])
        if legal:
            for t,(left,right) in enumerate(zip(history,history[1:])):
                old={c:i for i,c in enumerate(left)};new={c:i for i,c in enumerate(right)};blank=set(left[:3])
                for r,(a,b) in zip(m['witnesses'][panel][t],m['pairs']):
                    if r in signed:assert (a in blank)==(b in blank) and (old[a]<old[b])!=(new[a]<new[b])
    return chart,actions,head,decoded


def main():
    result=json.loads((HERE/'result.json').read_text());assert result['complete'] and not result['invalid']
    for p,h in result['hashes'].items():assert sha(ROOT/p)==h
    pre=json.loads((HERE/'preflight.json').read_text());assert pre['status']=='PASS'
    for p,h in pre['hashes'].items():assert sha(ROOT/p)==h
    small=json.loads((HERE/'tiny.json').read_text());assert len(small)==128;small_counts={'SAT':0,'UNSAT':0};unknown_checks=0
    for case in small:
        expected=small_semantic(case);assert expected==case['expected']
        windows=[('A',5,11,'B',5)];m=regenerate.build(case['rows'],case['last'],5,windows,case['chart'],legal=case['legal'])
        assert m['top']==case['variables'] and len(m['clauses'])==case['clauses']
        with Solver(name='m22',bootstrap_with=m['clauses']) as solver:
            assert solver.solve()==expected
            if expected:check_full(m,solver.get_model(),case['last'],case['rows'],windows,5,case['legal'])
        small_counts['SAT' if expected else 'UNSAT']+=1
        # Exercise unknown-action entry clauses independently: the second
        # fixed-identity self window is tautological, leaving the first action free.
        windows=[('A',5,11,'B',5),('A',0,1,'A',0)];m=regenerate.build(case['rows'],list(range(5)),5,windows,case['chart'],legal=case['legal'])
        truth=small_semantic(case,True)
        with Solver(name='m22',bootstrap_with=m['clauses']) as solver:
            assert solver.solve()==truth
            if truth:check_full(m,solver.get_model(),list(range(5)),case['rows'],windows,5,case['legal'])
        unknown_checks+=1
    corpus=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,corpus.values()))==1036
    sources=json.loads((ROOT/'experiments/moving_triple_blank/sources.json').read_text())
    for p in pre['known_sources']:
        rows=sources[p['source']]['panels'];m=regenerate.build(rows,p['actions'][-1],9,WINDOWS)
        assert hashlib.sha256(regenerate.dimacs(m)).hexdigest()==p['cnf_sha256']
        word={name:[allowed(9)[c] for c in commands] for name,commands in sources[p['source']]['inputs'].items()}
        values=regenerate.assignment(m,p['chart'],p['actions'],p['head'],word)
        assert hashlib.sha256(json.dumps(values).encode()).hexdigest()==p['assignment_sha256']
        check_full(m,values,p['actions'][-1],rows,WINDOWS)
    # N733's old geometry chart is an entry-order negative, independently rebuilt.
    old=json.loads((ROOT/'experiments/incremental_triple_words/actual_case007_t32_ctx1.model.json.witness.json').read_text())
    negative=regenerate.build(corpus,old['actions'][3],9,WINDOWS,old['chart'],legal=False)
    with Solver(name='m22',bootstrap_with=negative['clauses']) as solver:assert not solver.solve()
    saved_cases=json.loads((ROOT/'experiments/triple_action_cnf/result.json').read_text())['phases'];phases=[];verified=[]
    for j,phase in enumerate(result['phases']):
        name=['actual','source_0','source_1'][j];rows=corpus if j==0 else sources[j-1]['panels'];assert phase['name']==name and phase['cases']==saved_cases[j]['cases']
        attempted=[r for r in phase['trace'] if 'cnf_sha256' in r];sampled={id(r):r for r in (attempted[:1]+attempted[-1:])}
        sats=[r for r in phase['terminal'].values() if r['status']=='SAT']
        for r in sats:sampled[id(r)]=r
        for r in attempted:
            assert r['last']==phase['cases'][r['index']] and r['variables']==97059 and r['limit'] in (2,8,32,128)
            assert len(r['cnf_sha256'])==64
        for r in sampled.values():
            m=regenerate.build(rows,r['last'],9,WINDOWS);assert m['top']==r['variables'] and len(m['clauses'])==r['clauses']
            assert hashlib.sha256(regenerate.dimacs(m)).hexdigest()==r['cnf_sha256']
        for r in sats:
            prefix=f"{name}_{r['index']:03}";path=HERE/f'{prefix}.model.json';assert sha(path)==r['model_sha256']
            m=regenerate.build(rows,r['last'],9,WINDOWS);raw=regenerate.dimacs(m)
            assert gzip.open(HERE/f'{prefix}.cnf.gz','rb').read()==raw
            chart,actions,head,decoded=check_full(m,json.loads(path.read_text()),r['last'],rows,WINDOWS)
            path=HERE/f'{prefix}.key.json';assert sha(path)==r['key_sha256'];key=json.loads(path.read_text())
            assert chart==key['chart'] and head==key['initial_head'] and actions==key['actions']
            norm=[sum(1<<head.index(c) for c in range(9) if mask>>c&1) for mask in chart]
            assert norm==key['normalized_chart'];normdecode=replay(norm,rows,list(range(9)),9,True);assert normdecode is not None and normdecode['words']==decoded['words']
            moves=allowed(9);inputs={name:[moves.index(p) for p in word] for name,word in decoded['words'].items()};assert inputs==key['inputs']
            checked={'name':name,'case':r['index'],'full_cells':1036,'key_sha256':r['key_sha256'],'used_commands':len(set(c for row in inputs.values() for c in row))}
            if j:checked['exact_source_command_matches']=sum(a==b for name,row in inputs.items() for a,b in zip(row,sources[j-1]['inputs'][name]))
            verified.append(checked)
        expected='SAT' if sats else 'ALL_CASES_UNSAT_UNCERTIFIED' if len(phase['terminal'])==len(phase['cases']) else 'UNKNOWN_BUDGET';assert phase['status']==expected
        searches=[r for r in attempted if 'search_seconds' in r]
        phases.append({'name':name,'status':phase['status'],'seconds':phase['seconds'],'cases':len(phase['cases']),
                       'native_attempts':len(searches),'search_decisions':sum(r['stats']['decisions'] for r in searches),
                       'search_conflicts':sum(r['stats']['conflicts'] for r in searches),'cnf_samples_rebuilt':len(sampled)})
    out={'status':'PASS','small_fixed_chart_oracles':small_counts,'additional_unknown_entry_oracles':unknown_checks,
         'full_true_clause_assignments':2,'old_chart_entry_negative':True,'phases':phases,'full_physical_keys':verified,
         'actual_verdict':'VERIFIED_PHYSICAL_COMPATIBILITY' if any(v['name']=='actual' for v in verified) else 'INCONCLUSIVE_NO_KEY_NO_EXCLUSION',
         'result_sha256':sha(HERE/'result.json'),'auditor_sha256':sha(Path(__file__)),'independent_regenerator_sha256':sha(HERE/'regenerate.py'),
         'rebuild_scope':'all tiny/full supplied/SAT CNFs; first and last attempted CNF per phase; other UNKNOWN metadata only'}
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))


if __name__=='__main__':main()
