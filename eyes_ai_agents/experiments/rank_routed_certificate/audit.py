import hashlib
import importlib.util
import itertools
import json
import math
from collections import Counter
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
HELPER=ROOT/'experiments/rank_routed_piles/audit.py'
spec=importlib.util.spec_from_file_location('independent_rank_equations',HELPER); A=importlib.util.module_from_spec(spec); spec.loader.exec_module(A)

def integers(rows,words,model,start=0):
    post={tuple(v[1:]):j for j,v in enumerate(model['variables']) if v[0]=='post'}; out=[]
    for w,(a,s,b,t,l) in enumerate(words):
        for k in range(1,l):
            left,right=s+k,t+k; c,d=rows[a][left],rows[b][right]
            lp=[j for j,v in enumerate(rows[a][:left]) if j>=start and v==c]; rp=[j for j,v in enumerate(rows[b][:right]) if j>=start and v==d]
            if not lp or not rp: continue
            prevleft,prevright=lp[-1],rp[-1]
            sets=[set(rows[a][prevleft+1:left]),set(rows[b][prevright+1:right])]; size_difference=len(sets[0])-len(sets[1]); coeff={}
            for panel,end,seen,sign in [(a,left,sets[0],1),(b,right,sets[1],-1)]:
                for eye in seen:
                    previous=[j for j in range(end) if rows[panel][j]==eye][-1]; v=post[panel,previous]; coeff[v]=coeff.get(v,0)+sign
            v=post[a,prevleft]; coeff[v]=coeff.get(v,0)+size_difference
            out.append(dict(coefficients=sorted((v,c) for v,c in coeff.items() if c),rhs=size_difference,
                            coordinates=[w,a,left,b,right],previous=[prevleft,prevright]))
    return out

def combinations(base):
    out=[]; known=set(); descriptions=[[(i,1)] for i in range(len(base))]
    descriptions.extend([(i,1),(j,sign)] for i in range(len(base)) for j in range(i+1,len(base)) for sign in [1,-1])
    for terms in descriptions:
        values={}; rhs=0
        for j,scale in terms:
            rhs+=scale*base[j]['rhs']
            for v,c in base[j]['coefficients']: values[v]=values.get(v,0)+scale*c
        values={v:c for v,c in values.items() if c}; common=math.gcd(*([rhs]+list(values.values()))) or 1
        if values and values[min(values)]<0: common=-common
        key=(tuple(sorted((v,c//common) for v,c in values.items())),rhs//common)
        if key not in known:
            known.add(key); out.append(dict(coefficients=dict(key[0]),rhs=key[1],terms=terms,divisor=common))
    return out

def verify(model,base,proof,truth=None):
    n=len(model['variables']); representatives=list(range(n)); flips=[0]*n; combos=combinations(base)
    rows=[dict(variables=e['variables'],rhs=e['rhs']) for e in model['equations']]
    assert len(rows)==proof['original_xors'] and len(combos)==proof['integer_combinations']
    def normalized(j):
        coeff={}; rhs=combos[j]['rhs']
        for v,c in combos[j]['coefficients'].items():
            r=representatives[v]; rhs-=c*flips[v]; coeff[r]=coeff.get(r,0)+c*(1-2*flips[v])
        coeff={v:c for v,c in coeff.items() if c}; assert sum(coeff.values())==2*rhs
        return coeff,rhs
    def row_xor(terms):
        variables=set(); rhs=0
        assert len(set(terms))==len(terms)
        for j in terms:
            assert 0<=j<len(rows); e=rows[j]; variables.symmetric_difference_update(e['variables']); rhs^=e['rhs']
        return sorted(variables),rhs
    for step in proof['steps']:
        assert step['row']==len(rows); a,b=step['variables']; bit=step['rhs']; assert a<b and bit in (0,1)
        if step['kind']=='xor_alias': assert row_xor(step['terms'])==(step['variables'],bit)
        else:
            assert step['kind']=='integer_alias'; coeff,rhs=normalized(step['combination'])
            pivot=max(coeff,key=lambda v:(abs(coeff[v]),-v)); other=b if a==pivot else a
            assert pivot in (a,b) and other in coeff and other!=pivot
            assert abs(coeff[pivot])==sum(abs(c) for v,c in coeff.items() if v!=pivot)
            assert bit==int(coeff[pivot]*coeff[other]>0)
        ra,rb=representatives[a],representatives[b]; assert ra!=rb
        shift=flips[a]^flips[b]^bit; old=max(ra,rb); new=min(ra,rb)
        for v in range(n):
            if representatives[v]==old: representatives[v]=new; flips[v]^=shift
        rows.append(dict(variables=step['variables'],rhs=bit))
        if truth is not None: assert truth[a]^truth[b]==bit
    certificate=None
    if proof['status']=='UNSAT':
        if proof['kind']=='xor': assert row_xor(proof['contradiction'])==([],1)
        else:
            assert proof['kind']=='integer'; coeff,rhs=normalized(proof['integer_combination'])
            pivot=max(coeff,key=lambda v:abs(coeff[v])); rest=sum(abs(c) for v,c in coeff.items() if v!=pivot)
            assert abs(coeff[pivot])>rest
            certificate=dict(combination=proof['integer_combination'],base_terms=[[j,s] for j,s in combos[proof['integer_combination']]['terms']],
                             coefficients=sorted([[v,c] for v,c in coeff.items()]),rhs=rhs,pivot=pivot,pivot_abs=abs(coeff[pivot]),other_abs_sum=rest)
    else: assert proof['status'] in ('STALLED','LIMIT')
    if truth is not None:
        assert proof['status']!='UNSAT'
        assert all(sum(truth[v] for v in e['variables'])%2==e['rhs'] for e in model['equations'])
        assert all(sum(c*truth[v] for v,c in e['coefficients'])==e['rhs'] for e in base)
    return certificate

def rule_controls():
    checked=0
    for n in range(1,5):
        for coeff in itertools.product(range(-3,4),repeat=n):
            if not any(coeff) or sum(coeff)%2: continue
            largest=max(abs(c) for c in coeff); total=sum(abs(c) for c in coeff)
            if 2*largest<total: continue
            pivot=next(j for j,c in enumerate(coeff) if abs(c)==largest)
            for bits in itertools.product(range(2),repeat=n):
                if sum(c*b for c,b in zip(coeff,bits))!=sum(coeff)//2: continue
                assert 2*largest==total
                for j,c in enumerate(coeff):
                    if c and j!=pivot: assert bits[pivot]^bits[j]==int(c*coeff[pivot]>0)
            checked+=1
    return checked

def main():
    result=json.loads((HERE/'result.json').read_bytes())
    for path,h in result['hashes'].items(): assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==h
    assert rule_controls()==result['rule_controls']; small_unsat=0
    for c in result['small_controls']:
        verify(c['model'],c['integers'],c['proof']); n=len(c['model']['variables']); solutions=0
        for bits in itertools.product(range(2),repeat=n):
            if all(sum(bits[v] for v in e['variables'])%2==e['rhs'] for e in c['model']['equations']) and all(sum(bits[v]*coef for v,coef in e['coefficients'])==e['rhs'] for e in c['integers']): solutions+=1
        assert solutions==c['solutions']
        if c['proof']['status']=='UNSAT': assert solutions==0; small_unsat+=1
    old=json.loads((ROOT/'experiments/rank_routed_piles/result.json').read_bytes()); assert len(old['controls'])==len(result['physical_controls'])==24
    for source,saved in zip(old['controls'],result['physical_controls']):
        assert (source['seed'],source['phase'],source['start'])==(saved['seed'],saved['phase'],saved['start'])
        rows=[r[source['start']:] for r in source['rows']]; words=[(a,s-source['start'],b,t-source['start'],l) for a,s,b,t,l in A.WORDS]
        model=A.system(rows,0,source['phase'],words); base=integers(rows,words,model); verify(model,base,saved['proof'],source['truth'])
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; rows=[full[n] for n in A.NAMES]; assert sum(map(len,rows))==1036
    model=A.system(rows,0,0,A.WORDS); base=integers(rows,A.WORDS,model)
    assert model==result['model'] and json.loads(json.dumps(base))==result['integers']
    final=verify(model,base,result['proof']); assert result['proof']['status']=='UNSAT'
    reduced=json.loads((HERE/'reduced_certificate.json').read_bytes())
    assert reduced['source_receipt_sha256']==hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest()
    assert reduced['reduction_code_sha256']==hashlib.sha256((HERE/'reduce_certificate.py').read_bytes()).hexdigest()
    assert verify(model,base,reduced['proof'])==reduced['final_contradiction']==final
    used=sorted({j for s in reduced['proof']['steps'] for j in s['terms']}); assert used==reduced['source_xor_rows']
    used_words=sorted({model['equations'][j]['coordinates'][0] for j in used if model['equations'][j]['kind'].startswith('equal')})
    assert used_words==[0,1]
    scope=json.loads((HERE/'scope_check.json').read_bytes())
    assert scope['original_receipt_sha256']==hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest()
    assert scope['reduced_certificate_sha256']==hashlib.sha256((HERE/'reduced_certificate.json').read_bytes()).hexdigest()
    assert scope['scope_plan_sha256']==hashlib.sha256((HERE/'SCOPE_CHECK.md').read_bytes()).hexdigest()
    assert scope['scope_code_sha256']==hashlib.sha256((HERE/'scope_check.py').read_bytes()).hexdigest()
    assert [c['start'] for c in scope['cases']]==[0,1,2]
    for c in scope['cases']:
        translated=A.system(rows,c['start'],0,A.WORDS[:2]); first=integers(rows,A.WORDS[:2],translated,c['start'])[:1]
        assert translated==c['model'] and json.loads(json.dumps(first))==c['integers']
        assert c['status']=='CERTIFIED' and c['word_hypotheses']==[0,1]
        assert verify(translated,first,c['proof'])==c['final_contradiction']
    kinds=Counter(s['kind'] for s in result['proof']['steps'])
    report=dict(status='PASS',target_independently_certified_unsat=True,scope='odd-rank routing shared membership H1/H2 retained starts0/1/2',
                no_alphabet_or_first_order_bounds=True,no_native_solver_invoked=True,rule_controls=result['rule_controls'],
                mixed_controls=len(result['small_controls']),mixed_unsat_proofs=small_unsat,exposed_physical_controls=24,
                original_xors=len(model['equations']),original_integer_equalities=len(base),proof_aliases=dict(kinds),
                final_contradiction=final,receipt_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
                reduced_aliases=len(reduced['proof']['steps']),reduced_source_xor_rows=len(used),used_word_hypotheses=used_words,
                reduced_certificate_sha256=hashlib.sha256((HERE/'reduced_certificate.json').read_bytes()).hexdigest(),
                certified_retained_starts=[0,1,2],scope_certificate_sha256=hashlib.sha256((HERE/'scope_check.json').read_bytes()).hexdigest(),
                audit_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                independent_equation_helper_sha256=hashlib.sha256(HELPER.read_bytes()).hexdigest())
    (HERE/'audit.json').write_text(json.dumps(report,indent=2)+'\n'); print(json.dumps(report))

if __name__=='__main__': main()
