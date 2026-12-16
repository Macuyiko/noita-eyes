import hashlib, importlib.util, json, random
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
SOURCE=ROOT/'experiments/high_period_ic_and_structured_poly/run.py'
sp=importlib.util.spec_from_file_location('n780',SOURCE); old=importlib.util.module_from_spec(sp); sp.loader.exec_module(old)
CHARS=list('abcdefghijklmnopqrstuvwxyz0123456789 ')

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def build(rng,kind):
    if kind!='tokens83':
        _,pools=old.n771_mod.build_homophone_pools(rng)
        if kind=='affine37':
            a,b=rng.randrange(1,83),rng.randrange(1,83)
            g=[(a*x+b)%83 for x in range(83)]
            if g==list(range(83)):g=[(x+1)%83 for x in range(83)]
        else:
            g=list(range(83));rng.shuffle(g)
    else:
        g=list(range(83));rng.shuffle(g);pools=None
    step=list(range(83));rng.shuffle(step)
    if pools is None:
        alt1=list(range(83));rng.shuffle(alt1)
        alt2=list(range(83));rng.shuffle(alt2)
        pools={str(x):[x,alt1[x],alt2[x]] for x in range(83)}
    return dict(kind=kind,pools=pools,g=g,step=step)

def emit(cands,recent,kind):
    picked=next((x for x in cands if x not in recent[-2:]),None)
    if picked is None:
        picked=next((x for x in cands if x!=recent[-1]),
                    (recent[-1]+1)%83 if kind=='tokens83' else cands[0])
    return picked

def profile(a,b):
    ab={};ba={};bad=None
    for i,(x,y) in enumerate(zip(a,b)):
        if (x in ab and ab[x]!=y) or (y in ba and ba[y]!=x):bad=i;break
        ab[x]=y;ba[y]=x
    return dict(valid=bad is None,first_conflict=bad,R=len(a)-len(set(a)),
                distinct=len(set(a)),fixed=sum(x==y for x,y in ab.items()) if bad is None else None)

def measures(ct):
    h3=profile(ct['E4'][68:102],ct['W4'][71:105])
    h5=profile(ct['W1'][29:57],ct['E2'][34:62])
    both=all(x['valid'] and x['fixed']==0 and x['R']>=7 for x in (h3,h5))
    resync=ct['E1'][37:50]==ct['W1'][37:50]
    return dict(H3=h3,H5=h5,both_strong=both,resync13=resync,joint=both and resync)

def generate(pt,rng,key):
    gp=list(range(83));powers=[gp]
    for t in range(1,140):gp=[key['g'][x] for x in gp];powers.append(gp)
    ct={};states_checked=0;ambiguous=0;collision=None
    for name,seq in pt.items():
        L=list(range(83));out=[rng.randrange(83)];counter=0
        for t in range(1,len(seq)):
            choices={p:emit([L[powers[t][x]] for x in slots],out,key['kind']) for p,slots in key['pools'].items()}
            inv={};pair=None
            for p,c in choices.items():
                if c in inv:pair=[inv[c],p,c];break
                inv[c]=p
            states_checked+=1
            if pair is not None:
                ambiguous+=1
                if collision is None:collision=dict(panel=name,position=t,inputs=pair[:2],output=pair[2])
            token=str(seq[t]) if key['kind']=='tokens83' else seq[t]
            out.append(choices[token]);counter+=1
            if token==('35' if key['kind']=='tokens83' else '5') or counter>=65:
                counter=0;L=[key['step'][x] for x in L]
        ct[name]=out
    return ct,dict(states_checked=states_checked,ambiguous_states=ambiguous,first_collision=collision)

def main():
    frozen=json.loads((SOURCE.parent/'result.json').read_bytes())['models']
    cases=[]
    for kind,oldname in [('chars37','TwoRotor_37_k2_slow'),('tokens83','TwoRotor_83tok_k2_slow'),('affine37','AffineInner_37_k2_slow')]:
        for seed in range(780000,780016):
            rng=random.Random(seed)
            gen=old.n777_mod.make_83_token_panels if kind=='tokens83' else old.n771_mod.make_synthetic_plaintext
            pt=gen(rng);state=rng.getstate();key=build(rng,kind)
            ct,decode=generate(pt,rng,key)
            rng.setstate(state)
            if kind=='tokens83':ref=old.encrypt_two_rotor_83tok_k2(pt,rng,65)
            else:ref=old.encrypt_two_rotor_37_k2(pt,rng,65,kind=='affine37')
            assert ct==ref
            if kind=='tokens83':assert decode['ambiguous_states']==1027
            else:assert decode['ambiguous_states']==0
            prev=next(x for x in frozen[oldname]['samples'] if x['seed']==seed)
            cases.append(dict(kind=kind,seed=seed,key=key,plaintext=pt,ciphertext=ct,
                              decode=decode,anchors=measures(ct),old_anywhere_R=prev['max_R']))
    corpus=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,corpus.values()))==1036
    summary={}
    for kind in ['chars37','tokens83','affine37']:
        ss=[c for c in cases if c['kind']==kind]
        summary[kind]=dict(cases=len(ss),ambiguous_states=sum(c['decode']['ambiguous_states'] for c in ss),
            states_checked=sum(c['decode']['states_checked'] for c in ss),
            anywhere_R7=sum(c['old_anywhere_R']>=7 for c in ss),
            H3_strong=sum(c['anchors']['H3']['valid'] and c['anchors']['H3']['fixed']==0 and c['anchors']['H3']['R']>=7 for c in ss),
            H5_strong=sum(c['anchors']['H5']['valid'] and c['anchors']['H5']['fixed']==0 and c['anchors']['H5']['R']>=7 for c in ss),
            both_strong=sum(c['anchors']['both_strong'] for c in ss),joint=sum(c['anchors']['joint'] for c in ss))
    files=[HERE/'PLAN.md',Path(__file__),ROOT/'data/corpus.json',SOURCE,SOURCE.parent/'result.json',old.N771_HELPER,old.N777_HELPER,old.N779_HELPER]
    result=dict(hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in files},
                coordinates='zero-based/header-inclusive/half-open',observed=measures(corpus),summary=summary,cases=cases)
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(summary=summary,observed=result['observed']),indent=2))

if __name__=='__main__':main()
