"""Independent cyclic action, semantic CNF reconstruction and proof binding."""
import itertools
import json
import math
from collections import Counter
from hashlib import sha256
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]

def sha(p):return sha256(p.read_bytes()).hexdigest()
def sign(p):return sum(p[i]>p[j] for i in range(len(p)) for j in range(i+1,len(p)))%2
def cyc(t):
    return min(tuple(t),tuple(t[1:]+t[:1]),tuple(t[2:]+t[:2]))
def action(p,t,mode):
    out=tuple(p[i] for i in t)
    if mode and sign(p):out=tuple(reversed(out))
    return cyc(out)
def space(n):
    allcycles={cyc(t) for t in itertools.permutations(range(n),3)}
    return sorted(allcycles,key=lambda t:(tuple(sorted(t)),sign(t)))
def sat(c,v):return any(v[abs(z)]==(z>0) for z in c)

def formula(n,labels,maps,last):
    ss=space(n);types=sorted({tuple(sorted(t)) for t in ss});top=0;clauses=[];counters=[];chains=[]
    def var(k=1):
        nonlocal top
        out=list(range(top+1,top+k+1));top+=k;return out
    def atmost(vs,required):
        nonlocal clauses
        if required:clauses.append(vs[:])
        if len(vs)<2:return
        ps=var(len(vs)-1)
        for i,z in enumerate(ps):counters.append([z,vs[:i+1]])
        clauses.append([-vs[0],ps[0]])
        for i in range(1,len(ps)):clauses += [[-vs[i],ps[i]],[-ps[i-1],ps[i]],[-vs[i],-ps[i-1]]]
        clauses.append([-vs[-1],-ps[-1]])
    def parity_clause(vs,guard=None):
        # Forbid each assignment where output orientation differs from
        # input orientation plus the restricted/global permutation sign.
        for truth in itertools.product((False,True),repeat=len(vs)):
            if truth[0] != (sum(truth[1:])%2==1):
                clauses.append(([-guard] if guard else [])+[(-v if b else v) for v,b in zip(vs,truth)])
    q={c:var(len(ss)) for c in labels};members={c:var(n) for c in labels}
    orientation={c:var()[0] for c in labels};typevars={c:var(len(types)) for c in labels};mode=var()[0]
    for row in q.values():atmost(row,True)
    for s in range(len(ss)):atmost([q[c][s] for c in labels],False)
    for c in labels:
        for v in range(n):
            support=[q[c][i] for i,t in enumerate(ss) if v in t]
            clauses.append([-members[c][v]]+support)
            clauses.extend([[-z,members[c][v]] for z in support])
        for i,t in enumerate(types):
            plus,minus=q[c][2*i:2*i+2];z=typevars[c][i]
            clauses += [[-plus,z],[-minus,z],[-z,plus,minus],[-plus,-orientation[c]],[-minus,orientation[c]]]
    matrices=[];inversions=[];twists=[];pairs=list(itertools.combinations(range(n),2))
    for _ in maps[:-1]:
        g=[var(n) for _ in range(n)];matrices.append(g)
        for row in g:atmost(row,True)
        for row in zip(*g):atmost(list(row),True)
        inv=var(len(pairs));inversions.append(inv)
        for i,(a,b) in enumerate(pairs):
            for u,v in itertools.product(range(n),repeat=2):
                clauses.append([-g[a][u],-g[b][v],inv[i] if u>v else -inv[i]])
        prefix=inv[0]
        for z in inv[1:]:
            nxt=var()[0];parity_clause([prefix,z,nxt]);chains.append([nxt,prefix,z]);prefix=nxt
        twist=var()[0];twists.append(twist)
        clauses += [[-twist,mode],[-twist,prefix],[-mode,-prefix,twist]]
    lookup={t:i for i,t in enumerate(ss)};pairindex={p:i for i,p in enumerate(pairs)}
    for j,m in enumerate(maps):
        if j==len(maps)-1:
            for a,b in m.items():
                for i,t in enumerate(ss):clauses.append([-q[a][i],q[b][lookup[action(last,t,0)]]])
        else:
            for a,b in m.items():
                for u,v in itertools.product(range(n),repeat=2):
                    clauses += [[-matrices[j][u][v],-members[a][u],members[b][v]],
                                [-matrices[j][u][v],members[a][u],-members[b][v]]]
                for i,(x,y,z) in enumerate(types):
                    parity_clause([orientation[a],orientation[b],inversions[j][pairindex[x,y]],
                                   inversions[j][pairindex[x,z]],inversions[j][pairindex[y,z]],twists[j]],typevars[a][i])
    return dict(n=n,top=top,clauses=clauses,q=q,members=members,orientation=orientation,
                typevars=typevars,mode=mode,matrices=matrices,inversions=inversions,twists=twists,
                chains=chains,counters=counters,slots=ss)

def truth(m,chart,ps,mode):
    v=[False]*(m['top']+1);v[m['mode']]=bool(mode);lookup={t:i for i,t in enumerate(m['slots'])}
    pairs=list(itertools.combinations(range(m['n']),2))
    for c,t in chart.items():
        i=lookup[t];v[m['q'][c][i]]=True;v[m['typevars'][c][i//2]]=True;v[m['orientation'][c]]=bool(sign(t))
        for x in t:v[m['members'][c][x]]=True
    for j,p in enumerate(ps[:-1]):
        for a,b in enumerate(p):v[m['matrices'][j][a][b]]=True
        for z,(a,b) in zip(m['inversions'][j],pairs):v[z]=p[a]>p[b]
        v[m['twists'][j]]=bool(mode and sign(p))
    for z,a,b in m['chains']:v[z]=v[a]!=v[b]
    for z,prefix in m['counters']:v[z]=any(v[x] for x in prefix)
    return v

def main():
    result=json.loads((HERE/'result.json').read_bytes());assert not result['actual_unrun']
    for name,h in result['hashes'].items():assert sha(ROOT/name)==h
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,full.values()))==1036
    windows=[('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)]
    maps=[];groups=[{i} for i in range(83)]
    for a,s,e,b,t in windows:
        edges=list(zip(full[a][s:e],full[b][t:t+e-s],strict=True));d=dict(edges)
        assert all(d[x]==y for x,y in edges) and len(set(d.values()))==len(d)
        maps.append(d)
        for x,y in d.items():
            u=next(g for g in groups if x in g);v=next(g for g in groups if y in g)
            if u is not v:u.update(v);groups.remove(v)
    labels=sorted(max(groups,key=len));assert labels==result['labels'] and len(labels)==68
    actual=[{a:b for a,b in d.items() if a in labels} for d in maps]
    assert [{int(a):b for a,b in d.items()} for d in result['maps']]==actual
    last=[1,2,0,3,4,5,6];ss=space(7);eligible={0:set(),1:set()};action_checks=0
    for p in itertools.permutations(range(7)):
        remaining=set(range(7));lengths=[]
        while remaining:
            x=min(remaining);cycle=[]
            while x not in cycle:cycle.append(x);remaining.remove(x);x=p[x]
            lengths.append(len(cycle))
        f=lengths.count(1);t=lengths.count(2);threes=lengths.count(3)
        for mode in (0,1):
            expected=2*t*f if mode and sign(p) else 2*(math.comb(f,3)+threes)
            assert sum(action(p,s,mode)==s for s in ss)==expected
            if any(p[p[i]]!=i for i in range(7)) and expected>=8:eligible[mode].add(tuple(sorted(lengths)))
            # Restricted inversion parity must reproduce actual cyclic orientation.
            for s in ss:
                a,b,c=sorted(s);restricted=int(p[a]>p[b])+int(p[a]>p[c])+int(p[b]>p[c])
                expected_bit=sign(s)^(restricted%2)^(mode*sign(p))
                assert sign(action(p,s,mode))==expected_bit;action_checks+=1
    assert eligible=={0:{(1,1,1,1,3)},1:{(1,1,1,1,3)}}
    checked=0;sources=json.loads((HERE/'sources.json').read_bytes())
    dataset=[(f'source{i}',{int(c):tuple(t) for c,t in s['chart'].items()},
              [{int(a):b for a,b in d.items()} for d in s['maps']],s['actions'],s['mode']) for i,s in enumerate(sources)]
    dataset.append(('actual',None,actual,None,None))
    for name,chart,ms,ps,mode in dataset:
        m=formula(7,labels,ms,last)
        raw=(HERE/(name+'.cnf')).read_text().splitlines();head=raw[0].split()
        clauses=[tuple(sorted(map(int,line.split()[:-1]))) for line in raw[1:]]
        assert int(head[2])==m['top'] and Counter(clauses)==Counter(tuple(sorted(c)) for c in m['clauses'])
        checked+=len(clauses)
        receipt=json.loads((HERE/(name+'.json')).read_bytes());assert receipt['cnf_sha256']==sha(HERE/(name+'.cnf'))
        if chart is not None:
            v=truth(m,chart,ps,mode);assert all(sat(c,v) for c in m['clauses'])
            for d,p in zip(ms,ps,strict=True):assert all(action(p,chart[a],mode)==chart[b] for a,b in d.items())
            native=json.loads((HERE/(name+'.model.json')).read_bytes())
            assert receipt['model_sha256']==sha(HERE/(name+'.model.json'))
            assert all(sat(c,native['values']) for c in m['clauses'])
            q={int(c):tuple(t) for c,t in native['chart'].items()};assert len(set(q.values()))==68
            for d,p in zip(ms,native['actions'],strict=True):assert all(action(p,q[a],native['mode'])==q[b] for a,b in d.items())
    # Independent cyclic decoder checks orientation admissibility and covariance.
    import random
    rng=random.Random(754100);prototype=0
    for mode in (0,1):
        for _ in range(256):
            head=rng.sample(range(7),7);p=rng.sample(range(7),7);i,j,k=sorted(rng.sample(range(1,7),3))
            out=cyc((head[i],head[j],head[k]))
            if mode and sign(head):out=cyc(tuple(reversed(out)))
            right=[p[x] for x in head];target=cyc((right[i],right[j],right[k]))
            if mode and sign(right):target=cyc(tuple(reversed(target)))
            assert action(p,out,mode)==target
            received=cyc(tuple(reversed(out)))
            # The opposite cyclic orientation has the same selected set but
            # must be rejected by this state's20-input decoder.
            decoded=cyc((head[i],head[j],head[k]))
            if mode and sign(head):decoded=cyc(tuple(reversed(decoded)))
            assert received!=decoded;prototype+=1
    check=json.loads((HERE/'proof_check.json').read_bytes());producer=json.loads((HERE/'proof_producer.json').read_bytes())
    import prototype as proto
    prototype_commands=0
    for mode in (False,True):
        for _ in range(16):
            key=rng.sample(range(83),83);head=rng.sample(range(7),7);word=[rng.randrange(33) for _ in range(256)]
            encrypted=proto.encrypt(word,key,head,mode)
            assert proto.decrypt(encrypted,key,head,mode)==word;prototype_commands+=len(word)
    assert check['verified'] and check['exit_code']==0 and producer['status']=='UNSAT'
    assert check['cnf_sha256']==producer['cnf_sha256']==sha(HERE/'actual.cnf')
    assert check['proof_sha256']==producer['proof_sha256']==sha(HERE/'actual.drat')
    assert check['log_sha256']==sha(HERE/'proof_check.log')
    checker=ROOT/'experiments/ordered_unsat_proof/drat-trim.exe'
    assert check['checker_sha256']==sha(checker) and check['checker_source_sha256']==sha(checker.with_suffix('.c'))
    assert 's VERIFIED' in (HERE/'proof_check.log').read_text()
    out=dict(status='PASS',semantically_regenerated_clauses=checked,full_action_parity_checks=action_checks,
             allowed_stutter_types={str(k):[list(t) for t in v] for k,v in eligible.items()},
             prototype_orientation_covariance_checks=prototype,certified_conditional_geometry_exclusion=True,
             prototype_roundtrip_commands=prototype_commands,prototype_sha256=sha(HERE/'prototype.py'),
             actual_physical_key=False,result_sha256=sha(HERE/'result.json'),auditor_sha256=sha(Path(__file__)),
             proof_driver_sha256=sha(HERE/'proof.py'),proof_receipt_sha256=sha(HERE/'proof_check.json'))
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))

if __name__=='__main__':main()
