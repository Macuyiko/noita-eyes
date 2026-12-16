"""Literal deletion, Counter scores and every saved trial/state; no engine import."""
import collections,hashlib,json,math,sys
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;ROOT=P.parent.parent;sys.path.insert(0,str(ROOT))
from experiments.numeric_middle_deck.run import model
sha=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
raw=(P/'result.json').read_bytes();r=json.loads(raw);assert r['terminal']
cb=(ROOT/'data/corpus.json').read_bytes();actual=list(json.loads(cb)['full'].values());assert sha(cb)==r['corpus_sha256'] and sum(map(len,actual))==1036
for p,digest in r['dependencies'].items():assert sha((ROOT/p).read_bytes())==digest
models={lang:model(lang) for lang in r['sources']}
for lang,m in models.items():
    for k,v in r['sources'][lang].items():assert m[k]==v
def decode(rows,C,F):
    assert sorted(C)==list(range(83));out=[]
    for row in rows:
        previous=None;text=[]
        for current in row:
            available=C if previous is None else [v for v in C if v!=previous]
            text.append(F[available.index(current)]);previous=current
        out.append(text)
    return out
def score(rows,m):
    s=m['size'];counts=collections.Counter(v for row in rows for v in row);length=sum(counts.values());grams=collections.Counter(tuple(row[i:i+4]) for row in rows for i in range(len(row)-3))
    total=math.fsum(n*float(m['quad_scores'][((a*s+b)*s+c)*s+d]) for (a,b,c,d),n in grams.items())
    prior=-math.fsum(n*math.log(n/(length*float(m['unigrams'][c]))) for c,n in counts.items())
    return dict(total=total+prior,markov=total,monogram_prior=prior,chars=length,windows=sum(grams.values()),per_character=(total+prior)/length)
def assert_score(stored,rows,m):
    expected=score(rows,m)
    for k,v in expected.items():assert abs(v-stored[k])<1e-5
def audit_fit(fit,rows,m):
    assert fit['status']=='HEURISTIC_CANDIDATE' and len(fit['profiles'])==16
    for profile in fit['profiles']:
        assert sha(dump([profile['C'],profile['F']]))==profile['key_sha256'] and sum(profile['attempts'])==1000000
        assert all(0<=a<=b for a,b in zip(profile['accepted'],profile['attempts']))
        plain=decode(rows,profile['C'],profile['F']);assert_score(profile['score'],[a[:2*len(a)//3] for a in plain],m)
    selected=max(range(16),key=lambda i:fit['profiles'][i]['score']['total']);assert selected==fit['selected']
    key=fit['profiles'][selected];plain=decode(rows,key['C'],key['F']);assert plain==fit['decoded']
    assert [''.join(m['alphabet'][v] for v in row) for row in plain]==fit['texts']
    assert_score(fit['suffix_score'],[a[2*len(a)//3:] for a in plain],m)
for lang,plants in r['plants'].items():
    m=models[lang]
    for p,fit in zip(plants,r['fits'][lang]):
        assert sha(dump([p['C'],p['F']]))==p['key_sha256'] and sha(dump(p['rows']))==p['input_sha256'] and sha(dump(p['plaintext']))==p['plaintext_sha256']
        assert list(map(len,p['rows']))==list(map(len,actual))
        assert decode(p['rows'],p['C'],p['F'])==p['plaintext']
        source=m['values'][8*len(m['values'])//10:][p['offset']:p['offset']+1036].tolist()
        assert source==[v for row in p['plaintext'] for v in row]
        audit_fit(fit,p['rows'],m)
        right=sum(sum(a==b for a,b in zip(pred[2*len(truth)//3:],truth[2*len(truth)//3:])) for pred,truth in zip(fit['decoded'],p['plaintext']))
        assert right/348==fit['suffix_accuracy']
    admitted=all(f['status']=='HEURISTIC_CANDIDATE' and f['suffix_accuracy']>=.9 for f in r['fits'][lang]);assert admitted==r['actual_fits'][lang]['admitted']
    if not admitted:assert set(r['actual_fits'][lang])=={'admitted'}
    else:
        ctrlbytes=(ROOT/'experiments/omission_actual/inputs.json').read_bytes();assert sha(ctrlbytes)==r['control_sha256']
        control=next(c['full'] for c in json.loads(ctrlbytes)['cases'] if c['name']=='control')
        for name,rows in [('actual',actual),('control',control)]:audit_fit(r['actual_fits'][lang][name],rows,m)
tracebytes=(P/'trace.npz').read_bytes();assert sha(tracebytes)==r['trace_sha256'];z=np.load(P/'trace.npz')
rows=[row[:2*len(row)//3] for row in r['plants']['en'][0]['rows']];m=models['en']
C=z['initial_C'].tolist();F=z['initial_F'].tolist();current=score(decode(rows,C,F),m)['total'];assert abs(current-float(z['initial_score']))<1e-5;best=current;blocks=0
for step in range(512):
    TC=z['trial_C'][step].tolist();TF=z['trial_F'][step].tolist();delta,take,draw,total,kind=z['scores'][step];kind=int(kind)
    if kind==3:
        blocks+=1;different=[i for i in range(83) if C[i]!=TC[i]];a=min(different);c=max(different)+1;b=C.index(TC[a])
        assert a<b<c and TC==C[:a]+C[b:c]+C[a:b]+C[c:] and TF==F[:a]+F[b:c]+F[a:b]+F[c:]
        assert {v:F[i] for i,v in enumerate(C)}=={v:TF[i] for i,v in enumerate(TC)}
        before={v:C[i-1] if i else None for i,v in enumerate(C)};after={v:TC[i-1] if i else None for i,v in enumerate(TC)}
        assert sum(before[v]!=after[v] for v in before)<=3
    elif kind==0:assert C==TC and sum(a!=b for a,b in zip(F,TF))<=2
    else:
        diff=[i for i in range(83) if C[i]!=TC[i]];assert len(diff)==2 and F==TF
        if kind==1:assert diff[1]-diff[0]==1
    trialscore=score(decode(rows,TC,TF),m)['total'];assert abs(trialscore-current-delta)<1e-5
    temperature=15*math.exp(math.log(.5/15)*step/511);expected=delta>=0 or draw<math.exp(delta/temperature);assert bool(take)==expected
    if take:C,F,current=TC,TF,trialscore
    assert C==z['state_C'][step].tolist() and F==z['state_F'][step].tolist() and abs(current-total)<1e-5;best=max(best,current)
assert blocks>0 and abs(best-float(z['best_score']))<1e-5
assert abs(score(decode(rows,z['best_C'].tolist(),z['best_F'].tolist()),m)['total']-best)<1e-5
receipt=dict(result_sha256=sha(raw),checker_sha256=sha(Path(__file__).read_bytes()),block_trace_proposals=blocks,
             verified='Literal deletion/scalarCounter scores for all restartbestkeys/selection/fulltexts/plantaccuracies; all512trial-state/delta/Metropolis traces and recoveredblockcuts/preservation; source-input-key-code hashes. Model builder shared; not all native proposals or unique/globalkey proof.')
(P/'check_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
