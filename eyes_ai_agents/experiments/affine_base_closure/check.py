"""Independent N207 checks. Does not import the producer or prior solvers."""
import copy
import hashlib
import itertools
import json
import random
from collections import Counter
from pathlib import Path

P = Path(__file__).resolve().parent
ROOT = P.parents[1]
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
digest = lambda x: hashlib.sha256(json.dumps(x, separators=(',', ':')).encode()).hexdigest()
read = lambda p: json.loads((ROOT/p).read_text())


def involutions(items):
    if not items:
        yield {}
        return
    x, *rest = items
    for sub in involutions(rest):
        yield {**sub, x:x}
    for y in rest:
        for sub in involutions([z for z in rest if z != y]):
            yield {**sub, x:y, y:x}


def tiny():
    rows = []
    for n in range(2, 7):
        fs = sorted(tuple(d[i] for i in range(n)) for d in involutions(list(range(n))))
        for f in fs:
            inverse = [f.index(x) for x in range(n)]
            for bits in range(1 << n):
                S = {x for x in range(n) if bits >> x & 1}
                U = {0} | S
                U |= {f[x] for x in U}
                # Initial slots capable of reaching output: INVERSE operator BFS.
                reached, frontier = {0}, {0}
                while frontier:
                    next_frontier = set()
                    for p in frontier:
                        for s in S:
                            q = inverse[s if p == 0 else 0 if p == s else p]
                            assert q in U
                            next_frontier.add(q)
                    frontier = next_frontier - reached
                    reached |= frontier
                assert reached <= U and len(U) <= 2*(len(S)+1)
                for s in S:
                    # Explicit inverse operator on every point preserves U.
                    op = [inverse[s if x == 0 else 0 if x == s else x] for x in range(n)]
                    assert {op[x] for x in U} == U
                rows.append([n, list(f), bits, sorted(U), sorted(reached)])
    assert len(rows) == 5896
    return {'cases':len(rows), 'receipt_sha256':digest(rows)}


def check_classes(records):
    assert len(records) == 6806
    seen = set()
    for v in records:
        a,b = v['a'],v['b']
        assert (a,b) not in seen and 1 <= a <= 82 and 0 <= b < 83
        seen.add((a,b))
        f = [(a*p+b)%83 for p in range(83)]
        assert len(set(f)) == 83
        if a == 1:
            ls = [1]*83 if b == 0 else [83]
        else:
            order = next(d for d in [1,2,41,82] if pow(a,d,83) == 1)
            fixed = (-b*pow(a-1,-1,83))%83
            assert f[fixed] == fixed
            ls = [1]+[order]*(82//order)
        ls.sort()
        p = f[0]; r = 1
        while p != 0:
            p = f[p]; r += 1
            assert r <= 83
        family = 'involution' if max(ls)<=2 else 'long_output' if r>=41 else 'fixed_output' if r==1 and ls in ([1,82],[1,41,41]) else 'UNKNOWN'
        assert v['family']==family and v['cycle_lengths']==ls and v['output_cycle']==r
        if family == 'fixed_output':
            phi, ares = v['phi'],v['stride']
            assert sorted(phi)==list(range(83)) and phi[0]==0 and ares in [1,2]
            assert all(phi[f[p]]==1+(phi[p]-1+ares)%82 for p in range(1,83))
    assert len(seen)==6806
    return dict(Counter(x['family'] for x in records))


def source_truth(seed,i,lengths):
    rng = random.Random(seed)
    # Multiplicative orders, independently of cycle enumeration.
    a41 = next(a for a in range(2,83) if pow(a,41,83)==1)
    a82 = next(a for a in range(2,83) if pow(a,41,83)!=1 and pow(a,2,83)!=1)
    j,k = divmod(i,4)
    a,b = (1,0) if k==0 else (82,j%2) if k==1 else ([1,a41,a82][j%3],1) if k==2 else ([a41,a82][j%2],0)
    C = list(range(83)); rng.shuffle(C)
    reserve = list(range(1,83)); rng.shuffle(reserve)
    q = [0]+reserve
    f = [q[(a*q.index(p)+b)%83] for p in range(83)]
    S = sorted(rng.sample([p for p in range(83) if p!=f[0]],30))
    key={'a':a,'b':b,'C':C,'q':q,'f':f,'S':S}
    choices=[]
    for body in [False,True]:
        headers=[]; selectors=[]
        for n in lengths:
            headers.append(rng.randrange(83) if body else None)
            selectors.append([rng.choice(S) for _ in range(n-int(body))])
        choices.append((headers,selectors))
    return key,choices


def swap_positions(pos,s):
    return [s if p==0 else 0 if p==s else p for p in pos]


def deck(pos):
    return [pos.index(p) for p in range(83)]


def source_check(v,i,lengths):
    key,choices=source_truth(207001+i,i,lengths)
    assert v['seed']==207001+i and v['key']==key and v['key_sha256']==digest(key)
    C,f,S=key['C'],key['f'],key['S']
    r=1; p=f[0]
    while p!=0: p=f[p]; r+=1
    family='involution' if all(f[f[p]]==p for p in range(83)) else 'long_output' if r>=41 else 'fixed_output'
    assert v['family']==family
    checked=converted=0
    U=set([0]+S)
    while U!={f[p] for p in U}|U: U|={f[p] for p in U}
    for body,view,(headers,selectors) in zip([False,True],v['views'],choices):
        assert view['headers']==headers and view['selectors']==selectors
        assert view['framing']==('B' if body else 'A')
        eligible=set()
        for n,h,ss,row,state_hash in zip(lengths,headers,selectors,view['rows'],view['state_sha256']):
            assert len(row)==n
            pos=[C.index(c) for c in range(83)]
            states=[]; outputs=[]
            if body:
                pos=swap_positions(pos,pos[h]); states.append(deck(pos)); outputs.append(pos.index(0))
            for s in ss:
                pos=swap_positions([f[p] for p in pos],s)
                states.append(deck(pos)); outputs.append(pos.index(0))
            assert outputs==row and digest(states)==state_hash
            checked+=n
            assert all(x!=y for x,y in zip(row,row[1:]))
            if family=='involution':
                assert set(row)<={C[p] for p in U}|({h} if body else set())
            for c in set(row):
                locs=[t for t in range(int(body),2*n//3) if row[t]==c]
                for t,u in zip(locs,locs[1:]):
                    if u-t<=r:
                        eligible.add(u-t)
                        p=0
                        for _ in range(u-t):p=f[p]
                        assert ss[u-int(body)]==p
            if f[0]==0:
                # Verify transformed physical states by tracking CARD positions.
                pre=[C.index(c) for c in range(83)]
                if body:
                    pre=swap_positions(pre,pre[h])
                else:
                    pre=swap_positions([f[p] for p in pre],ss[0])
                assert deck(pre)==states[0]
                # Construct reserve coordinates from explicit position orbits.
                unused=set(range(1,83)); phi=[0]*83; cyc=[]
                while unused:
                    c=[]; x=min(unused)
                    while x in unused:
                        unused.remove(x);c.append(x);x=f[x]
                    cyc.append(c)
                assert len({len(c) for c in cyc})==1
                stride=(82//len(cyc[0]))%82
                for k,c in enumerate(cyc):
                    for j,p in enumerate(c):phi[p]=1+(k+stride*j)%82
                assert sorted(phi)==list(range(83))
                canon=[phi[p] for p in pre]
                for t,s in enumerate(ss if body else ss[1:],1):
                    inv=f.index(s)
                    assert inv!=0
                    pre=[f[p] for p in swap_positions(pre,inv)]
                    canon=swap_positions(canon,phi[inv])
                    canon=[0 if p==0 else 1+(p-1+stride)%82 for p in canon]
                    assert deck(pre)==states[t] and canon==[phi[p] for p in pre]
                    converted+=1
        assert view['eligible_repeat_gaps']==sorted(eligible) and len(eligible)<=30
    return checked,converted


def gap_check(rows,names,body):
    candidates=[]
    for j,(name,row) in enumerate(zip(names,rows)):
        prefix=row[int(body):2*len(row)//3]
        for card in set(prefix):
            loc=[t for t in range(int(body),2*len(row)//3) if row[t]==card]
            for t,u in zip(loc,loc[1:]):
                candidates.append((j,u,t,card,name))
    first={}
    for j,u,t,card,name in sorted(candidates):
        first.setdefault(u-t,{'panel':name,'card':card,'previous':t,'current':u,'interval':[t,u+1]})
    return {'events':len(candidates),'distinct_gaps':sorted(first),
            'certificate':[{'gap':d,**first[d]} for d in sorted(first) if d<=41][:31]}


def prior_checks(bindings,datasets):
    for p,h in bindings.items():assert sha(ROOT/p)==h
    a40=read('results/base_cycle_audit.json'); r40=read('results/base_cycle.json')
    assert a40['report_sha256']==sha(ROOT/'results/base_cycle.json')
    assert a40['checker_sha256']==sha(ROOT/'experiments/base_cycle/check.py')
    for p,h in r40['hashes'].items():assert sha(ROOT/p)==h
    assert a40['excluded_cycle_lengths']==list(range(32,84))
    for folder,known in [('iv_reserve_bounds','7a8eccf5224a0435d85814cef6cac3c7e02b17347f3a5f8195208466cd4215ef'),
                         ('iv_reserve_budget','cd3d86585338324b31bef43ee00372a0dd2a0b4acb1eedb571042b35edc3c619')]:
        p=ROOT/'experiments'/folder
        assert sha(p/'audit.json')==known
        a=read(f'experiments/{folder}/audit.json')
        assert a['report_sha256']==sha(p/'report.json') and a['checker_sha256']==sha(p/'check.py')
        for path,h in read(f'experiments/{folder}/report.json').get('bindings',{}).items():assert sha(ROOT/path)==h
    p=ROOT/'experiments/iv_reserve_budget'
    inp=read('experiments/iv_reserve_budget/inputs.json'); a=read('experiments/iv_reserve_budget/audit.json'); r=read('experiments/iv_reserve_budget/report.json')
    assert inp['datasets']==datasets and a['source_gate_passed'] and r['source_gate_passed']
    assert a['inputs_sha256']==r['inputs_sha256']==sha(p/'inputs.json')
    assert a['audit_core_sha256']==sha(p/'audit_core.py')
    for path,h in inp['bindings'].items():assert sha(ROOT/path)==h
    for path,h in read('experiments/iv_reserve_budget/registration_receipt.json')['artifacts'].items():assert sha(p/path)==h
    assert len(r['records'])==668 and r['actual_control_fits']==664 and not r['unrun']
    assert len(a['jobs'])==664
    for rec in r['records']:
        assert sha(p/rec['artifact']['path'])==rec['artifact']['sha256']
    for rec,job in zip(r['records'][4:],a['jobs']):
        assert rec['name']==job['name'] and rec['status']==job['status']=='UNSAT'
        assert rec['artifact']['sha256']==job['artifact_sha256']
    expected={f'{d}_a{a}_u{u}' for d in ['actual','joint0','joint1','global'] for a in [1,2] for u in range(83)}
    assert {j['name'] for j in a['jobs']}==expected
    assert all(d['both_representatives_excluded'] for d in a['dataset_summary'])
    n182=read('experiments/finnish_fixed_top/inputs.json')
    for j in [0,1]:assert datasets[j+1]['rows']==n182['controls'][j]['rows']
    pi=read('experiments/iv_reserve_bounds/report.json')['global_permutation']
    assert sorted(pi)==list(range(83))
    assert datasets[3]['rows']==[[pi[c] for c in row] for row in datasets[0]['rows']]
    return 664


def check_record(v,rows,names,prior):
    body=v['framing']=='B'
    assert v['framing'] in ['A','B']
    assert v['raw_sha256']==digest(rows)
    assert v['prefix_cells']==sum(2*len(row)//3-int(body) for row in rows)
    V=sorted(set(itertools.chain.from_iterable(row[:2*len(row)//3] for row in rows)))
    H=sorted({row[0] for row in rows})
    assert v['alphabet']==V and v['headers']==H
    assert v['gaps']==gap_check(rows,names,body)
    limit=62+(len(H) if body else 0)
    assert v['involution_upper']==limit
    branches={'involution':len(V)>limit, 'long_output':len(v['gaps']['certificate'])==31,
              'fixed_output':prior and all(x!=y for row in rows for x,y in zip(row,row[1:]))}
    assert v['excluded_branches']==branches
    assert v['status']==('EXCLUDED' if all(branches.values()) else 'UNKNOWN')


def main():
    r=json.loads((P/'report.json').read_text()); inp=json.loads((P/'inputs.json').read_text())
    for p,h in r['bindings'].items():assert sha(ROOT/p)==h
    corpus=read('data/corpus.json')
    assert sha(ROOT/'data/corpus.json')=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    assert inp['names']==corpus['names'] and inp['lengths']==[len(corpus['full'][n]) for n in corpus['names']]
    assert inp['datasets'][0]['rows']==[corpus['full'][n] for n in corpus['names']]
    assert tiny()==r['calibration']
    assert check_classes(r['classes'])==r['affine_partition']=={'involution':84,'long_output':6642,'fixed_output':80}
    assert len(inp['fixtures'])==32
    counts=[source_check(v,i,inp['lengths']) for i,v in enumerate(inp['fixtures'])]
    assert sum(c[0] for c in counts)==r['source_cells']==66304 and r['source_views']==64
    jobs=prior_checks(inp['bindings'],inp['datasets'])
    assert r['full_cells']==1036 and r['suffix_cells_unused']==348
    assert len(r['results'])==8
    for v in r['results']:
        ds=next(d for d in inp['datasets'] if d['name']==v['dataset'])
        check_record(v,ds['rows'],inp['names'],True)
    assert {(v['dataset'],v['framing']) for v in r['results']}=={(d['name'],f) for d in inp['datasets'] for f in ['A','B']}
    damages=0
    for which in ['gap','bound','branch','coordinate']:
        bad=copy.deepcopy(r['results'][0])
        if which=='gap':bad['gaps']['certificate'][0]['gap']+=1
        elif which=='bound':bad['involution_upper']+=1
        elif which=='branch':bad['excluded_branches']['fixed_output']=False
        else:bad['gaps']['certificate'][0]['previous']+=1
        try:check_record(bad,inp['datasets'][0]['rows'],inp['names'],True)
        except AssertionError:damages+=1
        else:raise AssertionError('damaged structural certificate accepted')
    out={'status':'PASS_AFFINE_BASE_CLOSURE_AUDIT','tiny_cases':5896,'affine_cases':6806,
         'supplied_key_views':64,'source_cells':66304,'converted_body_states':sum(c[1] for c in counts),
         'prior_exact_jobs_hash_linked':jobs,'prior_nodes_reaudited':False,
         'actual_control_framings':8,'damage_cases':damages,
         'actual_both_framings_excluded':all(v['status']=='EXCLUDED' for v in r['results'] if v['dataset']=='actual'),
         'report_sha256':sha(P/'report.json'),'inputs_sha256':sha(P/'inputs.json'),'checker_sha256':sha(Path(__file__)),
         'scope':'Only arbitrary common83reset/base conjugate to affine F83/base-before-single-top-swap/global<=30selectors; ordinary-first or free-IV-swap-first. No recovered key/plaintext/language/general cipher exclusion.'}
    (P/'audit.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out))


if __name__=='__main__':main()
