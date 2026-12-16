"""Calibration of a ciphertext-only initial-slot test on prose and unknown deck cuts."""
import hashlib
import itertools
import json
import random
from pathlib import Path
import numpy as np
from conditional_return_sites import template
from prose_return_sites import pieces
from naugam_slot_agreement import posterior,relabeled,score
from naugam_label_discrimination import replace_labels
from naugam_root_neighbors import ROOT,sha

D,S,K=30,11,37
PAIRS=list(itertools.product(range(3),range(3,9)))
LABELS=list(range(83));random.Random(1908).shuffle(LABELS)
FIT=LABELS[:41];EVAL=LABELS[41:]


def draw(text,ids,parts,seed):
    rng=random.Random(seed)
    alphabet=sorted(set(text));mapping=dict(zip(alphabet,rng.sample(range(K),len(alphabet))))
    selected={}
    for part in parts:
        pos=rng.randrange(len(text)-len(part)+1)
        for j,c in zip(part,text[pos:pos+len(part)]):selected[j]=mapping[c]
    headers=rng.sample(range(K),len(ids))
    return [[h]+[selected[i] for i in idx] for h,idx in zip(headers,ids.values())]


def encrypt(words,seed,mode):
    rng=random.Random(seed);root=rng.sample(range(83),83)
    offsets=[0]*9 if mode=='shared' else rng.sample(range(83),9)
    rows=[];roots=[]
    for q,word in zip(offsets,words):
        deck=rng.sample(range(83),83) if mode=='private' else root[-q:]+root[:-q]
        roots.append(deck.copy());row=[]
        for h in word:
            row.append(deck[h]);j=(h+D)%83;deck[h],deck[j]=deck[j],deck[h]
            deck=deck[-S:]+deck[:-S]
        rows.append(row)
    return rows,(offsets if mode!='private' else None),roots


def joint_phase(weights):
    # Fix panel A0 at zero. For each of the 83^2 remaining A phases,
    # each of the six B phases has its own independent 83-choice maximum.
    indices=(np.arange(83)[None,:]-np.arange(83)[:,None])%83
    totals=np.zeros((83,83))
    for j in range(6):
        totals+=np.max(weights[j][None,None,:]+weights[6+j][indices][:,None,:]+weights[12+j][indices][None,:,:],axis=2)
    a,b=map(int,np.unravel_index(totals.argmax(),totals.shape))
    right=[int(np.argmax(weights[j]+weights[6+j][indices[a]]+weights[12+j][indices[b]])) for j in range(6)]
    phases=[0,a,b]+right
    return phases,[(phases[b]-phases[a])%83 for a,b in PAIRS]


def evaluate(base,offsets):
    mats=[posterior(r,D,S,K) for r in base]
    ffts=[np.fft.fft(m,axis=1) for m in mats]
    def measures(ms,fs):
        values=[];picked=[];train=[];test=[]
        for a,b in PAIRS:
            overlap=83*np.fft.ifft(fs[a].conj()*fs[b],axis=1).real
            # One percent independent-slot mixture bounds the influence of a
            # single impossible location. Applied identically to all controls.
            log=np.log(.01+.99*np.maximum(0,overlap))
            train.append(log[FIT].sum(axis=0));test.append(log[EVAL].sum(axis=0))
            q=int(np.argmax(train[-1]))
            values.append(float(log[EVAL,q].sum()));picked.append(q)
        phases,joint=joint_phase(train)
        pooled=float(sum(w[q] for w,q in zip(test,joint))/len(test))
        return score(ms),sum(values)/len(values),picked,pooled,phases
    fixed,cut,picked,pooled,phases=measures(mats,ffts)
    controls=[]
    for i in range(24):
        changed,meta=replace_labels(base,190700+i)
        s,c,_,v,_=measures(relabeled(base,changed,mats),relabeled(base,changed,ffts))
        controls.append([s,c,meta['changed_cells'],v])
    def rank(x,idx):
        if x is None:return None
        return sum(row[idx] is not None and row[idx]>=x for row in controls)
    return dict(fixed=fixed,cut=cut,controls=controls,fixed_at_least=rank(fixed,0),cut_at_least=rank(cut,1),
                correct_cuts=None if offsets is None else sum(q==(offsets[b]-offsets[a])%83 for q,(a,b) in zip(picked,PAIRS)),
                fitted_cuts=picked,pooled=pooled,phases=phases,pooled_at_least=rank(pooled,3),
                pooled_correct=None if offsets is None else sum((phases[b]-phases[a]-offsets[b]+offsets[a])%83==0 for a,b in PAIRS))


if __name__=='__main__':
    known=[0,5,39,71,7,9,3,73,11]
    weights=np.zeros((18,83))
    for i,(a,b) in enumerate(PAIRS):weights[i,(known[b]-known[a])%83]=i+1
    assert joint_phase(weights)[0]==known
    source=ROOT/'data/corpus.json';data=json.loads(source.read_bytes())['full']
    ids=template(data);parts=pieces(ids)
    files=[source,Path(__file__)]+[Path(__file__).with_name(n+'.py') for n in ('conditional_return_sites','prose_return_sites','naugam_slot_agreement','naugam_label_discrimination')]
    out={'target':evaluate(list(data.values()),None)}
    for lang,file in [('en','english_grimm_source/en_space.txt'),('fi','lumikki_rank_source/fi_space.normalized.txt')]:
        p=ROOT/'experiments'/file;files.append(p);text=p.read_text(encoding='utf8')
        for seed in range(4):
            words=draw(text,ids,parts,19080+seed)
            for mode in ('shared','cut','private'):
                rows,offsets,roots=encrypt(words,20000+seed,mode)
                v=evaluate(rows,offsets)
                v.update(offsets=offsets,key_sha256=hashlib.sha256(json.dumps(roots).encode()).hexdigest(),
                         input_sha256=hashlib.sha256(json.dumps(rows).encode()).hexdigest())
                out[f'{lang}/{seed}/{mode}']=v
        print(lang,'done',flush=True)
    for mode in ('shared','cut','private','target'):
        values=[v for n,v in out.items() if n.split('/')[-1]==mode]
        print(mode,[(v['fixed_at_least'],v['cut_at_least'],v['pooled_at_least'],v['pooled_correct']) for v in values],flush=True)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=out,fit_labels=FIT,evaluation_labels=EVAL,frame='raw0, shared nonalphabetical roots or right cuts; held-out labels on already exposed data; 18 correlated cross-family comparisons',hashes={str(p.relative_to(ROOT)):sha(p) for p in files})))
