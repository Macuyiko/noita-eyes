import hashlib
import itertools
import json
import math
import random
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def projected(labels,initial,ct,param,keep_hashes=False):
    # Enumerate every legal head literally, rather than native's compressed
    # untouched/touched-successor generation or native hash table.
    p,d,s,k=param;where={c:i for i,c in enumerate(labels)}
    states={tuple(initial)};layers=[]
    def record():
        row=dict(count=len(states))
        if keep_hashes:row['state_set_sha256']=hashlib.sha256(b''.join(bytes(x)for x in sorted(states))).hexdigest()
        if keep_hashes and len(layers)<len(ct) and ct[len(layers)] in where:
            eye=ct[len(layers)];idx=where[eye]
            row['next_output']=eye;row['read_head_support']=sorted({x[idx]for x in states})
        layers.append(row)
    record()
    for step,eye in enumerate(ct):
        nextstates=set();idx=where.get(eye)
        for values in states:
            if idx is None:heads=[h for h in range(k)if h not in values]
            else:heads=[values[idx]]if values[idx]<k else[]
            for h in heads:
                partner=(h+d)%p
                swapped=[partner if x==h else h if x==partner else x for x in values]
                nextstates.add(tuple((x+s)%p for x in swapped))
        states=nextstates;record()
        if not states:break
        if keep_hashes and step%10==9:print('Independent layer',step+1,'states',len(states),flush=True)
    return layers

def accepts(key,ct,param):
    p,d,s,k=param;slots=list(key)
    for c in ct:
        h=slots.index(c)
        if h>=k:return False
        j=(h+d)%p;slots[h],slots[j]=slots[j],slots[h]
        slots=slots[-s:]+slots[:-s]if s else slots
    return True

def main():
    r=json.loads((HERE/'result.json').read_bytes())
    for path,h in r['hashes'].items():assert sha(ROOT/path)==h
    assert r['parameter']==[83,33,8,41]
    corpus=json.loads((ROOT/'data/corpus.json').read_bytes());rows=[corpus['full'][n]for n in corpus['names']]
    assert sum(map(len,rows))==1036 and r['ct']==rows[1][1:52]
    key=json.loads((ROOT/'experiments/naugam_resync_pairing/actual.json').read_bytes())['key']
    assert digest(key)==r['key_hash']=='c8110be846c046e082b6a1a77ffc59eb108939c3c4fac220969126cd977de8c7'
    assert accepts(key,r['ct'][:-1],r['parameter'])and not accepts(key,r['ct'],r['parameter'])
    pf=json.loads((HERE/'preflight.json').read_bytes());checks=0
    for case in pf['cases']:
        param=case['param'];p=param[0];labels=case['labels'];initial=case['initial'];ct=case['ct']
        layers=projected(labels,initial,ct,param)
        counts=[x['count']for x in layers];expected='UNSAT'if not counts[-1]else'PROJECTED_SAT'
        assert case['native']['status']==expected
        assert case['native']['counts']==counts+[-1]*(len(ct)+1-len(counts))
        valid=0
        for trial in itertools.permutations(range(p)):
            if not all(trial[x]==c for c,x in zip(labels,initial)):continue
            checks+=1;valid+=accepts(trial,ct,param)
        assert valid==case['valid_full_completions']
        assert expected!='UNSAT'or not valid
    assert checks==pf['full_key_checks']
    labels=sorted(set(r['ct']));kept=labels[:]
    assert labels==r['initial_labels']and len(labels)==32
    freq={c:r['ct'].count(c)for c in labels};order=sorted(labels,key=lambda c:(freq[c],c))
    for c,trial in zip(order,r['trials']):
        candidate=[x for x in kept if x!=c]
        assert trial['removed_candidate']==c and candidate==trial['labels']
        assert trial['deleted']==(trial['result']['status']=='UNSAT')
        if trial['deleted']:kept=candidate
    assert len(r['trials'])==32 and r['nogood']==[[c,key.index(c)]for c in kept]
    assert len(kept)==20 and all(set(kept)<=set(t['labels'])for t in r['trials']if t['deleted'])
    layers=projected(kept,[key.index(c)for c in kept],r['ct'],r['parameter'],True)
    counts=[row['count']for row in layers]
    assert counts==r['final']['counts']and len(counts)==52 and counts[-1]==0 and all(n>0 for n in counts[:-1])
    assert r['positive']['status']=='PROJECTED_SAT'and r['positive']['counts']==counts[:-1]
    for ren in r['renames']:
        mapping=random.Random(ren['seed']).sample(range(83),83);assert mapping==ren['mapping']
        # Renaming labels preserves their marked indices, initial positions and
        # every permitted head/position transition; all layers are identical.
        assert ren['result']['status']=='UNSAT'and ren['result']['counts']==counts
    save=dict(parameter=r['parameter'],scope='All full initial decks with these20 exact marked positions fail W1 raw[1:52); no reset hypothesis needed.',
        forbidden_conjunction=r['nogood'],valid_clause=[dict(card=c,operator='position !=',initial_slot=x)for c,x in r['nogood']],
        unconstrained_other_cards=63,full_permutation_completions=math.factorial(63),
        fraction_of_unconstrained_83_factorial=math.factorial(63)/math.factorial(83))
    (HERE/'forbidden_root_clause.json').write_text(json.dumps(save,indent=2)+'\n')
    (HERE/'independent_layers.json').write_text(json.dumps(layers,indent=2)+'\n')
    audit=dict(status='PASS',tiny_cases=len(pf['cases']),full_initial_completions=checks,
        independently_certified_actual_layers=len(layers),actual_peak_states=max(counts),nogood_bindings=len(kept),
        minimum_or_inclusion_minimal_claim=False,relative_forbidden_fraction=save['fraction_of_unconstrained_83_factorial'],
        result_hash=sha(HERE/'result.json'),checker_hash=sha(Path(__file__)),clause_hash=sha(HERE/'forbidden_root_clause.json'),layers_hash=sha(HERE/'independent_layers.json'))
    (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n');print(json.dumps(audit,indent=2))

if __name__=='__main__':main()
