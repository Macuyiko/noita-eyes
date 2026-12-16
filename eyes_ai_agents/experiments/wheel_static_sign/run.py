import hashlib
import itertools
import json
import random
import runpy
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT/'data/corpus.json'
SIGNED = HERE.parent/'signed_wheel'
SHARED = HERE.parent/'two_step_shared_chart'
N = 83
ALL = (1<<N)-1
BYTE = bytes(int(f'{v:08b}'[::-1],2) for v in range(256))
OLD = runpy.run_path(str(SHARED/'run.py'))
SIGNED_SOURCE = None


def sha(data):
    return hashlib.sha256(data).hexdigest()


def rotate(x,shift):
    shift %= N
    return ((x<<shift)|(x>>(N-shift)))&ALL


def reflect(x):
    # Reverse low 83 bits, then turn reversed index 82-i into -i.
    b = int.from_bytes(x.to_bytes(11,'little').translate(BYTE),'big')>>5
    return rotate(b,1)


def indices(mask):
    while mask:
        low=mask&-mask
        yield low.bit_length()-1
        mask^=low


def spread(reversed_bits,slots):
    res=0
    for h in slots:
        res |= rotate(reversed_bits,h)
    return res


def propagate(tree,width,step,known,layers,ranks=None):
    labels,links,_ = tree
    children = [tuple(x.values()) for x in links]
    q = list(ranks) if ranks is not None else [ALL]*N
    bits = list(known)
    summary=[]
    step_signs=(-step,step)
    for _ in range(layers):
        old_bits=bits.copy()
        heads = [tuple(h for h,u in enumerate(bits) if u in (-1,d)) for d in (0,1)]
        per_label = [[],[]]
        for d,slots in enumerate(heads):
            by_domain = {}
            for rank in q:
                if rank not in by_domain:
                    by_domain[rank]=spread(reflect(rank),slots)
                per_label[d].append(by_domain[rank])
        back=[ALL]*len(labels)
        edge_support=[(0,0)]*len(labels)
        for i in range(len(labels)-1,0,-1):
            post=ALL
            for child in children[i]:
                post&=back[child]
            c=labels[i]
            a=per_label[0][c]&rotate(post,-step_signs[0])
            b=per_label[1][c]&rotate(post,-step_signs[1])
            back[i]=a|b
            edge_support[i]=a,b
        if any(not (back[i]&1) for i in children[0]):
            return 'path',q,bits,summary
        fwd=[0]*len(labels)
        for c in children[0]:
            fwd[c]=1
        revised=q.copy()
        memo={}
        for i in range(1,len(labels)):
            c=labels[i]
            phase_all=fwd[i]
            supported=0
            phases=[phase_all&edge_support[i][d] for d in (0,1)]
            for d,p in enumerate(phases):
                if not p:
                    continue
                key=(d,p)
                if key not in memo:
                    memo[key]=spread(reflect(p),heads[d])
                supported |= memo[key]
                if not phases[1-d]:
                    reflected=reflect(p)
                    feasible=[]
                    for h in heads[d]:
                        if rotate(reflected,h)&q[c]:
                            feasible.append(h)
                            if len(feasible)>1:
                                break
                    assert feasible
                    if len(feasible)==1:
                        h=feasible[0]
                        if bits[h]==1-d:
                            return 'direction',q,bits,summary
                        bits[h]=d
            revised[c]&=supported
            if not revised[c]:
                return 'symbol',q,bits,summary
            post=rotate(phases[0],step_signs[0])|rotate(phases[1],step_signs[1])
            for child in children[i]:
                fwd[child]=post
        refined=OLD['retain_bijective'](revised)
        if refined is None:
            return 'matching',q,bits,summary
        summary.append((sum(v.bit_count() for v in refined),sum(x!=-1 for x in bits)))
        if refined==q and bits==old_bits:
            return 'stable',q,bits,summary
        q=refined
    return 'cap',q,bits,summary


def rejected(status):
    return status not in ('stable','cap')


def solve_case(job):
    kind,k,s,raw,rows,key=job
    tree=OLD['WHEEL']['build_trie'](rows)
    status,ranks,known,summary=propagate(tree,k,s,[-1]*k,16)
    result=dict(kind=kind,k=k,s=s,raw=raw,base_status=status,base_summary=summary,
                base_bits=known,base_ranks=ranks,probe=[],new_forced=[])
    if key:
        assert not rejected(status) and all((v>>r)&1 for v,r in zip(ranks,key['chart']))
        assert all(a in (-1,b) for a,b in zip(known,key['selector']))
    if rejected(status):
        return result
    for h,val in enumerate(known):
        if val!=-1:
            continue
        outcomes=[]
        for d in (0,1):
            bits=known.copy()
            bits[h]=d
            verdict,q,values,rounds=propagate(tree,k,s,bits,8,ranks)
            outcomes.append(dict(sign=d,status=verdict,trace=rounds))
            if key and key['selector'][h]==d:
                assert not rejected(verdict) and all((v>>r)&1 for v,r in zip(q,key['chart']))
                assert all(a in (-1,b) for a,b in zip(values,key['selector']))
        bad=[v['sign'] for v in outcomes if rejected(v['status'])]
        result['probe'].append(dict(head=h,outcomes=outcomes))
        if len(bad)==1:
            result['new_forced'].append([h,1-bad[0]])
        elif len(bad)==2:
            result['binary_obstruction']=h
    return result


def unit_cases():
    rng=random.Random(1197)
    for _ in range(100):
        x=rng.randrange(ALL+1)
        assert set(indices(reflect(x)))=={(-k)%N for k in indices(x)}
    # Reuse the fully exhaustive tiny matching controls of the frozen N1081 code.
    OLD['calibrate_matching']()
    # A shift table folded to the same 83-position alphabet: enumerate every
    # two-edge tiny path and compare the support stage to literal local routing.
    checks=0
    for s,h,d in itertools.product((27,37),range(4),(0,1)):
        row=[0,1]
        width=4
        roots=[ALL]*N
        roots[0]=1<<h
        roots[1]=sum(1<<p for p in range(N) if p!=h and 0<=(p+s*(2*d-1))%N<width)
        bits=[-1]*width
        bits[h]=d
        status,ranks,_,_=propagate(OLD['WHEEL']['build_trie']([row]),width,s,bits,8,roots)
        assert not rejected(status) and ranks[1]==roots[1]
        checks+=1
    return checks


def main():
    global SIGNED_SOURCE
    data=CORPUS.read_bytes()
    ct=json.loads(data)
    rows=[ct['full'][name] for name in ct['names']]
    assert sum(map(len,rows))==1036
    signed=(SIGNED/'result.json').read_bytes()
    prior=(SHARED/'result.json').read_bytes()
    assert json.loads(signed)['corpus_sha256']==json.loads(prior)['corpus_sha256']==sha(data)
    old_proofs=(ROOT/'experiments/two_step_balance_grid/proofs.json').read_bytes()
    proof_pairs={(x['framing'],tuple(x['pair'])) for x in json.loads(old_proofs)['records'] if x['checked']}
    history={f:{tuple(row[1]):row[3] for row in v['outcomes']} for f,v in json.loads(prior)['cases'].items()}
    SIGNED_SOURCE=runpy.run_path(str(SIGNED/'run.py'))
    jobs=[]
    for row in json.loads(signed)['cases']:
        if row['stage']!='plant':
            continue
        k,s,raw=(row[k] for k in ('k','s','raw'))
        frame='external' if raw else 'ordinary'
        pair=(s,N-s)
        assert history[frame][pair]=='stable' and (frame,pair) not in proof_pairs
        target=[r[raw:] for r in rows]
        control,key=SIGNED_SOURCE['plant'](target,N,k,s,row['seed'])
        assert key==row['known']
        jobs.extend([('eyes',k,s,raw,target,None),('plant',k,s,raw,control,key)])
    assert len(jobs)==52
    out=dict(corpus_sha256=sha(data),code_sha256=sha(Path(__file__).read_bytes()),
             signed_sha256=sha(signed),prior_sha256=sha(prior),older_proofs_sha256=sha(old_proofs),
             matching_code_sha256=sha((SHARED/'run.py').read_bytes()),tiny=unit_cases(),cases=[])
    with ProcessPoolExecutor(max_workers=8) as p:
        for case in p.map(solve_case,jobs):
            out['cases'].append(case)
            dest=HERE/'result.json'
            stage=dest.with_suffix('.tmp')
            stage.write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
            stage.replace(dest)
            print(case['kind'],case['k'],case['s'],case['raw'],case['base_status'],
                  case['base_summary'][-1] if case['base_summary'] else None,
                  len(case['new_forced']),case.get('binary_obstruction'),flush=True)


if __name__=='__main__':
    main()
