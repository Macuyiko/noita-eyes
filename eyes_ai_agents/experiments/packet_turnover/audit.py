import itertools
import json
import random
from pathlib import Path
from hashlib import sha256

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]

def digest(p):
    return sha256(p.read_bytes()).hexdigest()

def pairings(word,aux):
    sentinel=len(word)+1
    l={aux:sentinel,sentinel:aux}
    for a,b in zip(word[::2],word[1::2]):
        l[a]=b;l[b]=a
    walk=[aux]+[x for front,back in zip(word[::2],word[1::2]) for x in (back,front)]+[sentinel]
    k={}
    for a,b in zip(walk[::2],walk[1::2]):
        k[a]=b;k[b]=a
    return l,k

def connected(l,k):
    reached={0}
    while True:
        nxt=reached|{l[x] for x in reached}|{k[x] for x in reached}
        if nxt==reached:
            return len(reached)==len(l)
        reached=nxt

def encode_trace(rows,word,aux,prefix=True):
    for row in rows.values():
        deck=word[:]
        for c in row[2:2*len(row)//3 if prefix else len(row)]:
            if c==aux:
                continue
            pos=deck.index(c)
            if pos%2:
                return False
            deck=deck[:pos+2][::-1]+deck[pos+2:]
    return True

def inverse_history(rows,aux,total):
    history={('INITIAL',1):list(range(total))}
    for p,row in rows.items():
        forward=list(range(total));previous=row[1]
        for t in range(2,2*len(row)//3):
            c=row[t]
            if c==aux:
                continue
            forward=[c if v==previous else previous if v==c else v for v in forward]
            inverse=[0]*total
            for a,b in enumerate(forward):
                inverse[b]=a
            history[p,t]=inverse
            previous=c
    return history

def inspect(rows,cards,aux,fit,truth=None):
    total=2*cards+2;history=inverse_history(rows,aux,total)
    known=pairings(truth,aux) if truth is not None else None
    cutcount=0
    for item in fit['trace']:
        if 'mate' not in item:
            continue
        l=dict(enumerate(item['mate']));k=dict(enumerate(item['initial_contact']))
        for matching in (l,k):
            assert all(matching[i]!=i and matching[matching[i]]==i for i in range(total))
        assert l[aux]==total-1 and k[aux]==next(iter(rows.values()))[1]
        for cut in item['cuts']:
            c=set(cut['group']);d=set(cut['original_group']);inverse=history[cut['panel'],cut['raw']]
            assert d=={inverse[x] for x in c} and 0<len(c)<total
            assert all(l[x] in c for x in c) and all(k[x] in d for x in d)
            if known is not None:
                lt,kt=known
                assert any(lt[x] not in c for x in c) or any(kt[x] not in d for x in d)
            cutcount+=1
    if fit['status']=='COMPATIBLE':
        assert encode_trace(rows,fit['word'],aux)
    return cutcount

def audit_record(path):
    r=json.loads(path.read_bytes())
    assert all(digest(ROOT/p)==h for p,h in r['hashes'].items())
    for t in r['tiny']:
        rows=t['rows'];c0=next(iter(rows.values()))[1]
        words=[list(rest[:1])+[c0]+list(rest[1:]) for rest in itertools.permutations(x for x in range(6) if x!=c0)]
        exists=any(encode_trace(rows,w,6) for w in words)
        assert exists==(t['expected'] is not None)==(t['fit']['status']=='COMPATIBLE')
        inspect(rows,3,6,t['fit'])
    p=r['plant'];aux=p['auxiliary'];word=p['word']
    rng=random.Random(p['seed']);assert rng.randrange(83)==aux
    generated=[i for i in range(83) if i!=aux];rng.shuffle(generated);assert generated==word
    shape=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    for name,model in shape.items():
        deck=word[:];row=[rng.randrange(83),word[1]];plain=[]
        marker=rng.randrange(2,len(model))
        for t in range(2,len(model)):
            if t==marker:
                row.append(aux);plain.append(41)
            else:
                rank=rng.randrange(41);plain.append(rank);row.append(deck[2*rank])
                deck=deck[:2*rank+2][::-1]+deck[2*rank+2:]
        assert row==p['rows'][name] and plain==p['plain'][name]
        for rank in reversed(plain):
            if rank!=41:
                deck=deck[:2*rank+2][::-1]+deck[2*rank+2:]
        assert deck==word
    assert encode_trace(p['rows'],word,aux,False)
    cuts=inspect(p['rows'],41,aux,p['fit'],word)
    assert r['actual_fits']==0
    return r,dict(plant_status=p['fit']['status'],known_auxiliary=True,known_key_retained_cuts=cuts,actual_fits=0)

def main():
    transitions=0
    for cards in range(1,4):
        aux=2*cards
        for word in itertools.permutations(range(2*cards)):
            l,k=pairings(word,aux)
            for c in range(2*cards):
                prev=word[1]
                if c==prev:
                    continue
                def swap(v):
                    return c if v==prev else prev if v==c else v
                changed={swap(a):swap(b) for a,b in k.items()}
                assert connected(l,changed)==(word.index(c)%2==0)
                transitions+=1
    record=HERE/'result.json'
    r,checked=audit_record(record)
    assert transitions==r['exhaustive_transitions']==3674
    paths=[record,HERE/'PLAN.md',HERE/'run.py',Path(__file__),ROOT/'data/corpus.json']
    out=dict(hashes={str(p.relative_to(ROOT)):digest(p) for p in paths},
             exhaustive_transitions=transitions,tiny_oracles=12,**checked)
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({k:v for k,v in out.items() if k!='hashes'}))

if __name__=='__main__':
    main()
