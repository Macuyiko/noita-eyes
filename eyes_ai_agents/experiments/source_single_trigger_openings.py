"""Source retrieval via repeat/no-repeat signatures of known input class words."""
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import random

HERE=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def occurrences(text,prefix,length):
    start=text.find(prefix)
    while start>=0:
        if start+length<=len(text):yield start
        start=text.find(prefix,start+1)

def tag(c,trigger):
    if trigger=='distinct shuffles':return ord(c)
    if trigger=='Finnish vowels':return int(c in 'aeiouyäö')
    return int(c==trigger)

def signature(word,row,trigger):
    # For equal start/end heads and equal intervening updates, equality of
    # the two emissions is determined even when the entry decks differ.
    table={}
    for i,c in enumerate(word):
        bits=1
        for j in range(i+1,min(len(word),i+13)):
            bits=bits*512+tag(word[j-1],trigger)
            key=c,bits,word[j]
            same=row[i]==row[j]
            if key in table and table[key]!=same:return None
            table[key]=same
    return table

def start_pair(a,b,ca,cb,trigger):
    for i,(x,y) in enumerate(zip(a,b)):
        if (x==y)!=(ca[i]==cb[i]):return False
        if tag(x,trigger)!=tag(y,trigger):break
    return True

def main():
    source=HERE.parent/'data/corpus.json'
    prior=HERE/'source_prefix_tree/result.json'
    book=HERE/'lumikki_rank_source/fi_space.normalized.txt'
    old=json.loads(prior.read_bytes())
    assert old['normalized']['fi_space']['sha256']==sha(book)
    assert old['corpus_sha256']==sha(source)
    text=book.read_text(encoding='utf-8')
    data=json.loads(source.read_bytes())['full']
    rows={n:v[1:] for n,v in data.items()}
    old=old['sources']['fi_space']
    pairs=[(p['prefix'],q['prefix']) for p in old['p24'] for q in old['q_complete']
           if p['prefix'][:2]==q['prefix'][:2] and p['prefix'][2]!=q['prefix'][2]]
    alphabet=sorted(set(text))
    triggers=alphabet+['no trigger in source','Finnish vowels','distinct shuffles']
    def screen(ct):
        survivors=[]
        for a,b in pairs:
            starts=list(occurrences(text,a,len(ct['E1'])))
            for trig in triggers:
                if not start_pair(a,b,ct['E1'],ct['E4'],trig):continue
                for pos in starts:
                    w=text[pos:pos+len(ct['E1'])]
                    if signature(w,ct['E1'],trig) is not None:survivors.append((a,b,trig,pos))
        return survivors
    rng=random.Random(1892)
    root=rng.sample(range(83),83);moves=[rng.sample(range(83),83) for _ in range(2)]
    heads=dict(zip(alphabet,rng.sample(range(83),len(alphabet))))
    plant={}
    for n,start in old['witness'].items():
        word=text[start:start+len(rows[n])];deck=root[:];out=[]
        for c in word:
            out.append(deck[heads[c]])
            deck=[deck[j] for j in moves[int(c==' ')]]
        plant[n]=out
    recovered=screen(plant)
    true=old['witness']['E1']
    assert any(trig==' ' and start==true for a,b,trig,start in recovered)
    def join(ct,hits,required=None):
        def lcp(left,right):
            return next((i for i,(x,y) in enumerate(zip(left,right)) if x!=y),min(len(left),len(right)))
        @lru_cache(12000)
        def record(n,pos,trig):
            w=text[pos:pos+len(ct[n])]
            return w,signature(w,ct[n],trig)
        counts=[0]*10;examples={}
        for a,b,trig,start in hits:
            if required and (trig!=' ' or start!=required['E1']):continue
            if trig in examples:continue
            prefixes={'E1':a,'W1':a,'E2':a,'E4':b,'W4':b,'E5':b,'E3':b[:9],'W2':b[:5],'W3':b[:5]}
            def visit(selected,history):
                counts[len(selected)]+=1
                if len(selected)==len(prefixes):return dict(selected)
                n=list(prefixes)[len(selected)]
                positions=([required[n]] if required else [start] if n=='E1' else occurrences(text,prefixes[n],len(ct[n])))
                for pos in positions:
                    w,table=record(n,pos,trig)
                    if table is None or not w.startswith(prefixes[n]):continue
                    if any(lcp(w,v)!=lcp(ct[n],ct[m]) or not start_pair(w,v,ct[n],ct[m],trig)
                           for m,v in ((m,record(m,j,trig)[0]) for m,j in selected)):continue
                    if any(key in history and history[key]!=value for key,value in table.items()):continue
                    found=visit(selected+[(n,pos)],history|table)
                    if found:return found
                return None
            hit=visit([],{})
            if hit:examples[trig]=hit
        return dict(counts=counts,examples=examples)
    guided=join(plant,recovered,old['witness'])
    assert guided['examples'][' ']==old['witness']
    blind=join(plant,recovered)
    assert ' ' in blind['examples']
    target=screen(rows)
    joint=join(rows,[v for v in target if v[2] not in triggers[-2:]])
    comparisons={k:join(rows,[v for v in target if v[2]==k]) for k in triggers[-2:]}
    def summary(hits):
        return dict(hits=hits,by_trigger={t:sum(trig==t for a,b,trig,pos in hits) for t in triggers})
    return dict(comparisons=comparisons,joint=joint,blind=blind,guided=guided,pairs=pairs,alphabet=alphabet,target=summary(target),plant=summary(recovered),plant_true=true,
        starts={a:list(occurrences(text,a,len(rows['E1']))) for a,b in pairs},
        prefix_tests={t:sum(start_pair(a,b,rows['E1'],rows['E4'],t) for a,b in pairs) for t in triggers},
        keyHash=hashlib.sha256(bytes(root+moves[0]+moves[1]+list(heads.values()))).hexdigest(),
        frame='common raw1 reset, source zero-based normalized offsets. Previously exposed N250 Finnish Grimm spaces profile. Body comparisons E1 and E4; single triggering character, otherwise ordinary, emit then update. No guard.',
        hashes={p.name:sha(p) for p in (source,prior,book,Path(__file__))})

if __name__=='__main__':print(json.dumps(main()))
