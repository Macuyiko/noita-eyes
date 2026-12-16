import collections,hashlib,json,math,random,sys
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent;sys.path.insert(0,str(ROOT))
from experiments.literal_moving83.run import ALPHABETS,canonical,models,score
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
dump=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()

def decode(row,h,K,prefix=False):
    deck=list(range(83));out=[]
    for c in row[h:2*len(row)//3 if prefix else len(row)]:
        shift=K+deck[0]+1;ci=deck.index(c);pi=(ci-shift)%83
        out.append(deck[pi]);deck[pi],deck[ci]=deck[ci],deck[pi]
    return out

def encrypt(text,alphabet,K):
    deck=list(range(83));out=[]
    for ch in text:
        p=alphabet.index(ch);pi=deck.index(p);ci=(pi+K+deck[0]+1)%83
        out.append(deck[ci]);deck[ci],deck[pi]=deck[pi],deck[ci]
    return out

def search(name,rows,lms):
    candidates=[]
    for h in (0,1):
        for K in range(1,84):
            codes=[decode(row,h,K,True) for row in rows];scores={}
            for mode,alphabet in ALPHABETS.items():
                segments=[canonical(''.join(alphabet[v] for v in row),mode) for row in codes]
                for lang,lm in lms.items():scores[mode+'/'+lang]=score(segments,lm)
            candidates.append(dict(h=h,K=K,scores=scores))
    wins={}
    for h in (0,1):
        for mode in ALPHABETS:
            for lang in lms:
                field=mode+'/'+lang;eligible=[c for c in candidates if c['h']==h];top=max(c['scores'][field] for c in eligible)
                winner=min((c for c in eligible if c['scores'][field]>=top-1e-9),key=lambda c:c['K'])
                wins[f'{h}/{field}']=dict(h=h,K=winner['K'],mode=mode,language=lang,train_score=winner['scores'][field])
    folder=P/'freezes';folder.mkdir(exist_ok=True);path=folder/(name+'.json')
    path.write_text(json.dumps(wins,indent=2)+'\n')
    outputs={}
    for profile,key in wins.items():
        h=key['h'];alphabet=ALPHABETS[key['mode']];codes=[decode(row,h,key['K']) for row in rows]
        texts=[''.join(alphabet[v] for v in row) for row in codes]
        reserve=[text[2*len(row)//3-h:] for text,row in zip(texts,rows)]
        assert sum(map(len,reserve))==348
        outputs[profile]=dict(parameters=key,texts=texts,reserve_score=score([canonical(t,key['mode']) for t in reserve],lms[key['language']]),key_sha256=hashlib.sha256(dump(dict(initial=list(range(83)),**key))).hexdigest())
    return dict(candidates=candidates,freeze_sha256=sha(path),outputs=outputs)

def main():
    cp=ROOT/'data/corpus.json';raw=cp.read_bytes();rows=json.loads(raw)['full']
    assert sha(cp)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276' and sum(map(len,rows.values()))==1036
    source=ROOT/'experiments/transpose_circle/source/hutton.js'
    assert sha(source)=='79a9ed939bf14ee072df6df5d9f75998c72943f1c3a3035d8c75468a05cd2e24'
    lms,receipts=models();phrase='CHECK THE WHOLE MESSAGE. WE NEED A REAL KEY AND A CLEAR RESULT. CASE 0123456789? '
    rng=random.Random(285001);plants=[]
    for mode,alphabet in ALPHABETS.items():
        for h in (0,1):
            K=1 if h==0 else 83;plain=[];encoded=[]
            for i,row in enumerate(rows.values()):
                text=''.join(phrase[(7*i+j)%len(phrase)] for j in range(len(row)-h))
                if mode=='base83':text=text.replace(' ','_')
                plain.append(text);encoded.append(([rng.randrange(83)] if h else [])+encrypt(text,alphabet,K))
            name=f'plant_{mode}_{h}';fit=search(name,encoded,lms);chosen=fit['outputs'][f'{h}/{mode}/en']
            assert chosen['parameters']['K']==K and chosen['texts']==plain
            plants.append(dict(name=name,mode=mode,h=h,K=K,plaintext=plain,rows=encoded,result=fit))
            print(name,'recovered',flush=True)
    ctrlpath=ROOT/'experiments/omission_actual/inputs.json';ctrl=json.loads(ctrlpath.read_bytes())
    assert sha(ctrlpath)=='72d7c97ed01c1af3fdcad315c558a1fcfc04cb551a8540309b52258e5688ff28'
    control=next(c['full'] for c in ctrl['cases'] if c['name']=='control')
    actual=search('actual',list(rows.values()),lms);controls=search('control',control,lms)
    deps=[P/'run.py',P/'PLAN.md',ROOT/'experiments/literal_moving83/run.py',source]
    result=dict(corpus_sha256=sha(cp),control_sha256=sha(ctrlpath),models=receipts,alphabets=ALPHABETS,
                dependencies={str(p.relative_to(ROOT)):sha(p) for p in deps},plants=plants,actual=actual,control=controls)
    (P/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:dict(K=v['parameters']['K'],prefix=v['parameters']['train_score'],reserve=v['reserve_score'],opening=v['texts'][0][:70]) for k,v in actual['outputs'].items()},indent=2))

if __name__=='__main__':main()
