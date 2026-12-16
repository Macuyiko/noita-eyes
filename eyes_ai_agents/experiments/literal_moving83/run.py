import collections,hashlib,itertools,json,math,random,re,unicodedata
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
ALPHABETS={'ascii32':''.join(chr(i) for i in range(32,115)),'base83':'0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz#$%*+,-.:;=?@[]^_{|}~'}
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def canonical(text,mode):return (text.replace('_',' ') if mode=='base83' else text).upper()
def normalized(path):
    lines=path.read_text(encoding='utf-8-sig').splitlines();a=next(i for i,x in enumerate(lines) if x.startswith('*** START OF '));b=next(i for i,x in enumerate(lines) if x.startswith('*** END OF '))
    text=unicodedata.normalize('NFC','\n'.join(lines[a+1:b])).upper().translate(str.maketrans('ÄÖÅ','AOA'));text=' '.join(text.split())
    return ''.join(c for c in text if 32<=ord(c)<=126)
def models():
    result={};receipts={}
    for language in ['en','fi']:
        path=P.parent/'homophonic_language/resources'/(language+'.txt');text=normalized(path);train=text[:7*len(text)//10];counts=collections.Counter(train[i:i+4] for i in range(len(train)-3));den=len(train)-3+.1*95**4
        result[language]=(dict((g,math.log10((n+.1)/den)) for g,n in counts.items()),math.log10(.1/den))
        receipts[language]=dict(path=str(path.relative_to(R)),raw_sha256=sha(path),normalized_sha256=hashlib.sha256(text.encode()).hexdigest(),train_sha256=hashlib.sha256(train.encode()).hexdigest(),train_chars=len(train))
    return result,receipts
def score(segments,model):
    table,floor=model;return math.fsum(table.get(text[i:i+4],floor) for text in segments for i in range(len(text)-3))
def decode(row,h,K,prefix):
    circle=list(range(83));out=[]
    for c in row[h:2*len(row)//3 if prefix else len(row)]:
        ci=circle.index(c);pi=(ci-K)%83;out.append(circle[pi]);circle[pi],circle[ci]=circle[ci],circle[pi]
    return out
def search(name,rows,lms):
    candidates=[];wins={}
    for h in [0,1]:
        for K in range(1,83):
            codes=[decode(row,h,K,True) for row in rows];scores={}
            for mode,alphabet in ALPHABETS.items():
                segments=[canonical(''.join(alphabet[v] for v in code),mode) for code in codes]
                for language,model in lms.items():scores[mode+'/'+language]=score(segments,model)
            candidates.append(dict(h=h,K=K,scores=scores))
    for h in [0,1]:
        for mode in ALPHABETS:
            for language in lms:
                key=mode+'/'+language;eligible=[x for x in candidates if x['h']==h];best=max(x['scores'][key] for x in eligible);chosen=min((x for x in eligible if x['scores'][key]>=best-1e-9),key=lambda x:x['K'])
                wins[f'{h}/{key}']=dict(h=h,mode=mode,language=language,K=chosen['K'],train_score=chosen['scores'][key])
    freeze=dict(dataset=name,parameters=wins,code_sha256=sha(Path(__file__)))
    folder=P/'freezes';folder.mkdir(exist_ok=True);fp=folder/(name+'.json');fp.write_text(json.dumps(freeze,indent=2)+'\n')
    outputs={}
    for profile,key in wins.items():
        h=key['h'];K=key['K'];mode=key['mode'];alphabet=ALPHABETS[mode];codes=[decode(row,h,K,False) for row in rows]
        texts=[''.join(alphabet[v] for v in code) for code in codes];train=[text[:2*len(row)//3-h] for text,row in zip(texts,rows)];reserve=[text[2*len(row)//3-h:] for text,row in zip(texts,rows)]
        assert sum(map(len,reserve))==348
        assert abs(score([canonical(t,mode) for t in train],lms[key['language']])-key['train_score'])<1e-8
        outputs[profile]=dict(parameters=key,texts=texts,reserve_score=score([canonical(t,mode) for t in reserve],lms[key['language']]),prefix_input_alphabet=len(set(itertools.chain.from_iterable(code[:2*len(row)//3-h] for code,row in zip(codes,rows)))),key_sha256=hashlib.sha256(json.dumps(dict(initial=list(range(83)),**key),sort_keys=True,separators=(',',':')).encode()).hexdigest())
    return dict(candidates=candidates,freeze_sha256=sha(fp),outputs=outputs)
def encode(text,alphabet,K):
    circle=list(range(83));out=[]
    for ch in text:
        p=alphabet.index(ch);pi=circle.index(p);ci=(pi+K)%83;out.append(circle[ci]);circle[pi],circle[ci]=circle[ci],circle[pi]
    return out
def main():
    assert all(len(a)==len(set(a))==83 for a in ALPHABETS.values())
    upstream=P/'source/base83.ts';source=upstream.read_text();chars=re.findall(r'"(.)"',source.split('];')[0]);assert ''.join(chars)==ALPHABETS['base83']
    lms,receipts=models();cp=R/'data/corpus.json';assert sha(cp)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276';c=json.loads(cp.read_text())['full'];assert sum(map(len,c.values()))==1036
    rng=random.Random(258001);phrase='THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG. CASE 0123456789: 42? CHECK EVERY SYMBOL. ';plants=[]
    for mode,alphabet in ALPHABETS.items():
        for h in [0,1]:
            K=17 if h==0 else 59;plain=[];rows=[]
            for i,row in enumerate(c.values()):
                text=''.join(phrase[(7*i+j)%len(phrase)] for j in range(len(row)-h));text=text.replace(' ','_') if mode=='base83' else text
                raw=([rng.randrange(83)] if h else [])+encode(text,alphabet,K);plain.append(text);rows.append(raw)
            name='plant_'+mode+'_'+str(h);fit=search(name,rows,lms);chosen=fit['outputs'][f'{h}/{mode}/en'];assert chosen['parameters']['K']==K and chosen['texts']==plain
            plants.append(dict(name=name,mode=mode,h=h,K=K,plaintext=plain,rows=rows,result=fit))
    controlpath=P.parent/'omission_actual/inputs.json';control=json.loads(controlpath.read_text())['control']['rows']
    actual=search('actual',list(c.values()),lms);comparison=search('control',control,lms)
    result=dict(corpus_sha256=sha(cp),control_sha256=sha(controlpath),source_sha256=sha(upstream),code_sha256=sha(Path(__file__)),plan_sha256=sha(P/'PLAN.md'),alphabets=ALPHABETS,models=receipts,plants=plants,actual=actual,control=comparison)
    (P/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({profile:dict(K=x['parameters']['K'],train=x['parameters']['train_score'],reserve=x['reserve_score'],support=x['prefix_input_alphabet'],opening=x['texts'][0][:65]) for profile,x in actual['outputs'].items()}))
if __name__=='__main__':main()
