"""Independent stdlib audit of projected charts and literal physical replay."""
import hashlib
import itertools
import json
from pathlib import Path
import re
import importlib.util

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WINDOWS = [('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)]
TRIPLES = list(itertools.combinations(range(9),3))
MASKS = [sum(1<<c for c in p) for p in TRIPLES]
ALLOWED = [p for p in TRIPLES if p not in [(0,1,2),(3,4,5),(0,3,4),(0,1,3)]]
FRAMES = list(itertools.product(list(itertools.permutations(range(3))),list(itertools.permutations(range(3,9)))))
CYCLE_AUDIT = ROOT/'experiments/moving_triple_cycle_types/audit.py'
_spec=importlib.util.spec_from_file_location('independent_cycle_audit',CYCLE_AUDIT)
cycles=importlib.util.module_from_spec(_spec); _spec.loader.exec_module(cycles)


def partitions(n,minimum=1):
    if not n: yield ()
    for first in range(minimum,n+1):
        for rest in partitions(n-first,first): yield (first,)+rest


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def transport(rows):
    edges = {}
    for name,row in rows.items():
        board = [-1]+list(range(83)); blank = 0; path = []
        for c in row:
            target = board.index(c); path.append([blank,target])
            board[blank],board[target] = board[target],board[blank]; blank = target
        edges[name] = path
    maps = []
    for a,s,e,b,t in WINDOWS:
        m = {}
        for k in range(e-s):
            for x,y in zip(edges[a][s+k],edges[b][t+k]):
                assert x not in m or m[x]==y
                m[x]=y
        assert len(set(m.values()))==len(m); maps.append(m)
    return maps,edges


def chart(masks,actions,maps,n):
    domain = [sum(1<<c for c in p) for p in itertools.combinations(range(n),3)]
    assert sorted(masks)==sorted(domain) and masks[0]==7
    for p,m in zip(actions,maps,strict=True):
        assert sorted(p)==list(range(n))
        for x,y in m.items():
            assert sum(1<<p[c] for c in range(n) if masks[x]>>c&1)==masks[y]


def fit(name,f,maps,n):
    assert f==json.loads((HERE/f'{name}.json').read_text())
    assert f['log_sha256']==sha(HERE/f'{name}.log')
    text=(HERE/f'{name}.log').read_text()
    search=re.search(r'Starting search at ([0-9.]+)s',text)
    assert f['search_start_seconds']==(float(search[1]) if search else None)
    for field in ('branches','conflicts'):
        values=re.findall(r'(?m)^'+field+r': (\d+)',text)
        assert values and int(values[-1])==f[field]
    assert f['seed']==726 and f['hints']==0 and f['workers']==(1 if n==5 else 16)
    allowed=[]
    for m in maps:
        closed,paths=cycles.signature(m)
        allowed.append([list(part) for part in partitions(n) if cycles.fits(tuple(closed),tuple(paths),tuple(cycles.inventory(part)))])
    assert allowed==f['allowed_card_cycle_types']
    tables=json.loads((HERE/'canonical_tables.json').read_text())
    expected=[p for p in tables[str(n)] if cycles.lengths(p) in allowed[-1]]
    assert expected==f['canonical_actions']
    if f['status'] in ('FEASIBLE','OPTIMAL'):
        chart(f['masks'],f['actions'],maps,n)
        assert f['actions'][-1] in expected
        for action,types in zip(f['actions'],allowed):
            actual=cycles.lengths(action); assert actual in types
            for d in range(1,n+1):
                count=0
                for c in range(n):
                    x=c
                    for _ in range(d): x=action[x]
                    count+=x==c
                assert count==sum(length for length in actual if d%length==0)


def physical(masks,rows,head0):
    initial=[-1]*84
    for c,mask in enumerate(masks[1:]):
        initial[MASKS.index(mask)]=c
    words={}
    for name,row in rows.items():
        board=initial[:]; head=list(head0); moves=[]
        for t,c in enumerate(row):
            triple=TRIPLES[board.index(c)]
            p=tuple(i for i,x in enumerate(head) if x in triple)
            if p not in ALLOWED:
                return None,{'kind':'EXCLUDED_INPUT','panel':name,'position':t,'input_positions':list(p)}
            moves.append(ALLOWED.index(p))
            before=TRIPLES.index(tuple(sorted(head[:3])))
            order=list(p)+[i for i in range(9) if i not in p]
            head=[head[i] for i in order]
            after=TRIPLES.index(tuple(sorted(head[:3])))
            assert board[before]==-1 and board[after]==c
            board[before],board[after]=board[after],board[before]
        # Reverse the complete state path as a separate direction check.
        for move,c in zip(reversed(moves),reversed(row)):
            p=ALLOWED[move]; order=list(p)+[i for i in range(9) if i not in p]
            prior=[None]*9
            for new,old in enumerate(order):
                prior[old]=head[new]
            after=TRIPLES.index(tuple(sorted(head[:3])))
            before=TRIPLES.index(tuple(sorted(prior[:3])))
            assert board[after]==-1 and board[before]==c
            board[before],board[after]=board[after],board[before]; head=prior
        assert head==list(head0) and board==initial
        words[name]=moves
    for j,(a,s,e,b,t) in enumerate(WINDOWS):
        for k in range(e-s):
            if words[a][s+k]!=words[b][t+k]:
                return None,{'kind':'WORD_MISMATCH','window':j,'offset':k}
    return words,None


def validation(v,masks,rows):
    for j,expected in enumerate(v['frames']):
        front,tail=FRAMES[j]
        _,error=physical(masks,rows,front+tail)
        assert error==expected
    if v['status']=='ALL_FRAMES_REJECTED':
        assert len(v['frames'])==4320
    elif v['status']=='PHYSICAL_KEY_FOUND':
        front,tail=FRAMES[len(v['frames'])]
        assert list(front+tail)==v['successful_frame']
        words,error=physical(masks,rows,front+tail)
        assert error is None and words==v['inputs']
        key=v['key']; assert key['initial_head']==list(range(9))
        renamed=[sum(1<<list(front+tail).index(c) for c in range(9) if mask>>c&1) for mask in masks]
        keymasks=[7]+[MASKS[key['initial_board'].index(c)] for c in range(83)]
        assert renamed==keymasks
        words,error=physical(keymasks,rows,range(9))
        assert words==v['inputs'] and error is None
        assert hashlib.sha256(json.dumps(key,sort_keys=True,separators=(',',':')).encode()).hexdigest()==v['key_sha256']
    else:
        assert v['status']=='UNKNOWN_VALIDATION_BUDGET' and len(v['frames'])<4320


def main():
    result=json.loads((HERE/'result.json').read_text()); assert result['complete']
    for path,digest in result['hashes'].items():
        assert sha(ROOT/path)==digest
    table_audit=json.loads((HERE/'table_audit.json').read_text())
    assert table_audit['status']=='PASS' and table_audit['table_sha256']==sha(HERE/'canonical_tables.json')
    assert table_audit['auditor_sha256']==sha(HERE/'table_audit.py')
    small=json.loads((HERE/'tiny.json').read_text()); assert len(small)==16
    for j,c in enumerate(small):
        mapping={int(k):v for k,v in c['mapping'].items()}
        # Exhaust all 120 identity actions and all marked-token conjugacy types.
        def sig(p):
            unseen=set(range(len(p))); lengths=[]; marked=0
            while unseen:
                start=min(unseen); cycle=[]; x=start
                while x not in cycle:
                    cycle.append(x); x=p[x]
                assert x==start; unseen.difference_update(cycle); lengths.append(len(cycle))
                if 0 in cycle: marked=len(cycle)
            return sorted(lengths),marked
        triples=list(itertools.combinations(range(5),3)); signatures=[]
        for perm in itertools.permutations(range(5)):
            signatures.append(sig([triples.index(tuple(sorted(perm[c] for c in t))) for t in triples]))
        assert (sig([mapping[i] for i in range(10)]) in signatures)==c['expected']
        assert c['fit']['status']==('OPTIMAL' if c['expected'] else 'INFEASIBLE')
        fit(f'tiny_{j}',c['fit'],[mapping],5)
    corpus=json.loads((ROOT/'data/corpus.json').read_text())['full']; assert sum(map(len,corpus.values()))==1036
    cycle_bindings=json.loads((HERE/'cycle_bindings.json').read_text())
    assert len(cycle_bindings)==30 and [b['partition'] for b in cycle_bindings]==[list(p) for p in partitions(9)]
    for j,b in enumerate(cycle_bindings):
        mapping={int(k):v for k,v in b['mapping'].items()}
        fit(f'cycle_bind_{j:02}',b['fit'],[mapping],9)
        assert b['fit']['status']=='OPTIMAL' and cycles.lengths(b['fit']['actions'][0])==b['partition']
    sources=json.loads((HERE/'sources.json').read_text())
    assert sources==json.loads((ROOT/'experiments/moving_triple_blank/sources.json').read_text())
    for j,(s,binding) in enumerate(zip(sources,result['binding'],strict=True)):
        rows=s['panels']; maps,_=transport(rows)
        assert binding['maps']==[{str(k):v for k,v in m.items()} for m in maps]
        fit(f'truth_bind_{j}',binding['fit'],maps,9)
        rename={int(k):v for k,v in binding['oracle_rename'].items()}
        assert sorted(rename.values())==list(range(9)) and {rename[c] for c in range(3)}==set(range(3))
        truth=[7]+[MASKS[s['initial_board'].index(c)] for c in range(83)]
        transformed=[sum(1<<rename[c] for c in range(9) if mask>>c&1) for mask in truth]
        assert transformed==binding['fit']['masks']
        p=binding['oracle_action']; conjugated=[None]*9
        for c in range(9): conjugated[rename[c]]=rename[p[c]]
        assert conjugated in binding['fit']['canonical_actions']
        validation(binding['validation'],binding['fit']['masks'],rows)
    checks=[]
    assert [p['name'] for p in result['phases']]==['actual','source_0','source_1']
    for p in result['phases']:
        name=p['name']; rows=corpus if name=='actual' else sources[int(name[-1])]['panels']
        maps,edges=transport(rows); phase=p['phase']
        assert edges==p['transport_edges'] and p['maps']==[{str(k):v for k,v in m.items()} for m in maps]
        assert phase==json.loads((HERE/f'{name}.json').read_text()) and phase['budget']==180
        blocked=[]
        for j,record in enumerate(phase['trace']):
            f=record['fit']; fit(f'{name}_{j:02}',f,maps,9)
            assert f['blocked_charts']==len(blocked)
            if 'validation' in record:
                assert f['masks'] not in blocked
                validation(record['validation'],f['masks'],rows)
                if record['validation']['status']=='ALL_FRAMES_REJECTED': blocked.append(f['masks'])
        assert blocked==phase['blocked_charts']
        active=set().union(*(set(m)|set(m.values()) for m in maps))
        checks.append({'name':name,'status':phase['status'],'seconds':phase['seconds'],
                       'fits':[{k:f['fit'][k] for k in ('status','search_start_seconds','branches','conflicts')} for f in phase['trace']],
                       'inactive_tokens':sorted(set(range(84))-active)})
    recovered=all(p['phase']['status']=='PHYSICAL_KEY_FOUND' for p in result['phases'][1:])
    out={'status':'PASS','tiny_cases':16,'cycle_type_bindings':30,'binding_full_replays':2,'phases':checks,
         'both_recovery_controls_pass':recovered,'actual_verdict':'VERIFIED_MODEL_COMPATIBILITY' if result['phases'][0]['phase']['status']=='PHYSICAL_KEY_FOUND' else 'INCONCLUSIVE_NO_EXCLUSION',
         'result_sha256':sha(HERE/'result.json'),'auditor_sha256':sha(Path(__file__)),
         'independent_cycle_auditor_sha256':sha(CYCLE_AUDIT),
         'table_audit_sha256':sha(HERE/'table_audit.json')}
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n'); print(json.dumps(out))


if __name__=='__main__':
    main()
