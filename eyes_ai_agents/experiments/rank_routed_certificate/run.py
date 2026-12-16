import hashlib
import importlib.util
import itertools
import json
import math
import random
from collections import Counter
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
BASE=ROOT/'experiments/rank_routed_piles/run.py'
spec=importlib.util.spec_from_file_location('frozen_rank_parity',BASE); P=importlib.util.module_from_spec(spec); spec.loader.exec_module(P)

def integers(rows,words,model):
    post={(v[1],v[2]):j for j,v in enumerate(model['variables']) if v[0]=='post'}; out=[]
    for w,(a,s,b,t,l) in enumerate(words):
        for k in range(1,l):
            u,v=s+k,t+k; c,d=rows[a][u],rows[b][v]
            aa=[j for j in range(u) if rows[a][j]==c]; bb=[j for j in range(v) if rows[b][j]==d]
            if not aa or not bb: continue
            ap,bp=max(aa),max(bb); left=set(rows[a][ap+1:u]); right=set(rows[b][bp+1:v]); delta=len(left)-len(right)
            coeff=Counter()
            for eye in left: coeff[post[a,max(j for j in range(u) if rows[a][j]==eye)]]+=1
            for eye in right: coeff[post[b,max(j for j in range(v) if rows[b][j]==eye)]]-=1
            coeff[post[a,ap]]+=delta
            out.append(dict(coefficients=sorted((x,c) for x,c in coeff.items() if c),rhs=delta,
                            coordinates=[w,a,u,b,v],previous=[ap,bp]))
    return out

def combinations(rows):
    out=[]; seen=set()
    for terms in ([[(i,1)] for i in range(len(rows))]+[[(i,1),(j,sign)] for i in range(len(rows)) for j in range(i+1,len(rows)) for sign in (1,-1)]):
        coeff=Counter(); rhs=0
        for i,sign in terms:
            rhs+=sign*rows[i]['rhs']
            for v,c in rows[i]['coefficients']: coeff[v]+=sign*c
        coeff={v:c for v,c in coeff.items() if c}; divisor=math.gcd(rhs,*(coeff.values())) or 1
        if coeff and coeff[min(coeff)]<0: divisor=-divisor
        key=(tuple(sorted((v,c//divisor) for v,c in coeff.items())),rhs//divisor)
        if key in seen: continue
        seen.add(key); out.append(dict(coefficients=list(key[0]),rhs=key[1],terms=terms,divisor=divisor))
    return out

class DSU:
    def __init__(self,n): self.p=list(range(n)); self.bit=[0]*n
    def find(self,v):
        if self.p[v]!=v:
            parent=self.p[v]; root,parity=self.find(parent); self.p[v]=root; self.bit[v]^=parity
        return self.p[v],self.bit[v]
    def union(self,a,b,rhs):
        x,u=self.find(a); y,v=self.find(b)
        if x==y: assert u^v==rhs; return False
        self.p[max(x,y)]=min(x,y); self.bit[max(x,y)]=u^v^rhs; return True

def normalize(eq,dsu):
    coeff=Counter(); rhs=eq['rhs']
    for v,c in eq['coefficients']:
        root,flip=dsu.find(v); coeff[root]+=c*(1-2*flip); rhs-=c*flip
    return {v:c for v,c in coeff.items() if c},rhs

def xor_reduce(rows):
    basis={}
    for j,e in enumerate(rows):
        mask=sum(1<<v for v in e['variables']); rhs=e['rhs']; proof=1<<j
        while mask:
            p=mask.bit_length()-1
            if p not in basis: basis[p]=(mask,rhs,proof); break
            a,b,c=basis[p]; mask^=a; rhs^=b; proof^=c
        if not mask and rhs: return None,[j for j in range(len(rows)) if proof>>j&1]
    for p in sorted(basis):
        a,b,c=basis[p]
        for q in sorted(basis):
            if q>p and basis[q][0]>>p&1:
                x,y,z=basis[q]; basis[q]=(x^a,y^b,z^c)
    return basis,None

def prove(model,integer_rows):
    rows=[dict(variables=e['variables'],rhs=e['rhs']) for e in model['equations']]; original=len(rows)
    combos=combinations(integer_rows); n=len(model['variables']); dsu=DSU(n); steps=[]
    for round in range(20):
        basis,contradiction=xor_reduce(rows)
        if contradiction is not None: return dict(status='UNSAT',kind='xor',contradiction=contradiction,steps=steps,rounds=round+1,original_xors=original,integer_combinations=len(combos))
        groups={}; changed=False
        for v in range(n):
            mask,rhs,proof=basis[v] if v in basis else (0,0,0)
            expr=mask^(1<<v) if v in basis else 1<<v
            if expr not in groups: groups[expr]=(v,rhs,proof); continue
            u,rr,pp=groups[expr]; x,a=dsu.find(u); y,b=dsu.find(v); bit=rhs^rr
            if x==y: assert a^b==bit; continue
            terms=proof^pp; terms=[j for j in range(len(rows)) if terms>>j&1]
            step=dict(kind='xor_alias',variables=sorted([u,v]),rhs=bit,terms=terms,row=len(rows)); steps.append(step)
            rows.append(dict(variables=step['variables'],rhs=bit)); dsu.union(u,v,bit); changed=True
        for j,eq in enumerate(combos):
            while True:
                coeff,rhs=normalize(eq,dsu); assert sum(coeff.values())==2*rhs
                if not coeff:
                    assert rhs==0; break
                pivot=max(coeff,key=lambda v:(abs(coeff[v]),-v)); rest=sum(abs(c) for v,c in coeff.items() if v!=pivot)
                if abs(coeff[pivot])>rest:
                    return dict(status='UNSAT',kind='integer',integer_combination=j,steps=steps,rounds=round+1,original_xors=original,integer_combinations=len(combos))
                if abs(coeff[pivot])!=rest: break
                other=min(v for v in coeff if v!=pivot); bit=int(coeff[pivot]*coeff[other]>0)
                step=dict(kind='integer_alias',variables=sorted([pivot,other]),rhs=bit,combination=j,row=len(rows)); steps.append(step)
                rows.append(dict(variables=step['variables'],rhs=bit)); dsu.union(pivot,other,bit); changed=True
        if not changed: return dict(status='STALLED',steps=steps,rounds=round+1,original_xors=original,integer_combinations=len(combos))
    return dict(status='LIMIT',steps=steps,rounds=20,original_xors=original,integer_combinations=len(combos))

def rule_controls():
    cases=0
    for n in range(1,5):
        for coeff in itertools.product(range(-3,4),repeat=n):
            if not any(coeff) or sum(coeff)%2: continue
            pivot=max(range(n),key=lambda v:abs(coeff[v])); rest=sum(abs(c) for j,c in enumerate(coeff) if j!=pivot)
            if abs(coeff[pivot])<rest: continue
            solutions=[bits for bits in itertools.product(range(2),repeat=n) if sum(c*b for c,b in zip(coeff,bits))==sum(coeff)//2]
            if abs(coeff[pivot])>rest: assert not solutions
            else:
                for bits in solutions:
                    assert all(bits[pivot]^bits[j]==int(coeff[pivot]*coeff[j]>0) for j in range(n) if j!=pivot and coeff[j])
            cases+=1
    return cases

def small_controls():
    rng=random.Random(661999); out=[]
    for n in range(1,9):
        for _ in range(8):
            model=dict(variables=list(range(n)),equations=[dict(variables=[v for v in range(n) if rng.randrange(2)],rhs=rng.randrange(2)) for _ in range(rng.randrange(7))])
            ints=[]
            for _ in range(4):
                coeff=[rng.randrange(-3,4) for _ in range(n)]
                if sum(coeff)%2: coeff[0]+=1
                ints.append(dict(coefficients=[(v,c) for v,c in enumerate(coeff) if c],rhs=sum(coeff)//2))
            proof=prove(model,ints); solutions=[]
            for bits in itertools.product(range(2),repeat=n):
                if all(sum(bits[v] for v in e['variables'])%2==e['rhs'] for e in model['equations']) and all(sum(c*bits[v] for v,c in e['coefficients'])==e['rhs'] for e in ints): solutions.append(bits)
            if proof['status']=='UNSAT': assert not solutions
            for step in proof['steps']: assert all(bits[step['variables'][0]]^bits[step['variables'][1]]==step['rhs'] for bits in solutions)
            out.append(dict(model=model,integers=ints,proof=proof,solutions=len(solutions)))
    return out

def main():
    rules=rule_controls(); small=small_controls(); print('rules',rules,'64 mixed controls PASS',flush=True)
    old=json.loads((ROOT/'experiments/rank_routed_piles/result.json').read_bytes()); controls=[]
    for s in old['controls']:
        model=P.system(s['rows'],83,0,s['phase'],P.WORDS) if s['start']==0 else None
        # This certificate experiment's coordinate convention is raw0. Reuse
        # raw1/2 source bodies by explicitly removing their external prefixes.
        rows=[rr[s['start']:] for rr in s['rows']]; words=[(a,u-s['start'],b,v-s['start'],l) for a,u,b,v,l in P.WORDS]
        model=P.system(rows,83,0,s['phase'],words); ints=integers(rows,words,model); proof=prove(model,ints); truth=s['truth']
        assert proof['status']!='UNSAT'
        assert all(sum(c*truth[v] for v,c in e['coefficients'])==e['rhs'] for e in ints)
        assert all(truth[e['variables'][0]]^truth[e['variables'][1]]==e['rhs'] for e in proof['steps'])
        controls.append(dict(seed=s['seed'],phase=s['phase'],start=s['start'],proof=proof))
    print('24 exposed physical controls PASS',flush=True)
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; rows=[full[n] for n in P.NAMES]; assert sum(map(len,rows))==1036
    model=P.system(rows,83,0,0,P.WORDS); ints=integers(rows,P.WORDS,model); proof=prove(model,ints)
    paths=[ROOT/'data/corpus.json',BASE,HERE/'PLAN.md',Path(__file__),ROOT/'experiments/rank_routed_piles/result.json']
    out=dict(rule_controls=rules,small_controls=small,physical_controls=controls,model=model,integers=ints,proof=proof,
             hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
    (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n'); print(json.dumps(dict(status=proof['status'],kind=proof.get('kind'),rounds=proof['rounds'],aliases=len(proof['steps']),original_xors=proof['original_xors'],integer_combinations=proof['integer_combinations'])))

if __name__=='__main__': main()
