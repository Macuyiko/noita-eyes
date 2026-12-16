"""Backward optimality and Counter scoring reused in form from N299's audit.
Forward tie replay/dense model building are shared; no native optimizer import.
"""
import collections,math,re,unicodedata
from pathlib import Path
from experiments.polyphonic_viterbi.reference import decode as tied_decode
ROOT=Path(__file__).resolve().parents[2]

def backwards(row,key,quad,s):
    if len(row)<4:return 0.
    future=[0.]*8
    for t in range(len(row)-4,-1,-1):
        now=[]
        for state in range(8):
            a,b,c=[key[2*row[t+j]+((state>>(2-j))&1)] for j in range(3)]
            prefix=(a*s+b)*s+c
            now.append(max(float(quad[prefix*s+key[2*row[t+3]+bit]])+future[((state&3)<<1)|bit] for bit in (0,1)))
        future=now
    return max(future)

def source_counts(lang,m,sha):
    raw=(ROOT/'experiments/homophonic_language/resources'/f'{lang}.txt').read_bytes();assert sha(raw)==m['source_sha256']
    txt=raw.decode('utf-8-sig');start=re.search(r'^\*\*\* START OF .*\*\*\*\s*$',txt,re.M);end=re.search(r'^\*\*\* END OF .*\*\*\*\s*$',txt,re.M)
    alphabet=m['alphabet'];text=unicodedata.normalize('NFC',txt[start.end():end.start()]).lower()
    text=' '.join(''.join(c if c in alphabet[:-1] else ' ' for c in text).split())
    assert sha(text.encode())==m['normalized_sha256']
    values=[alphabet.index(c) for c in text];assert values==m['values'].tolist()
    train=values[:7*len(values)//10];s=len(alphabet)
    cs={k:collections.Counter(tuple(train[t:t+k]) for t in range(len(train)-k+1)) for k in range(1,5)}
    contexts={k:collections.Counter(tuple(train[t:t+k-1]) for t in range(len(train)-k+1)) for k in (2,3,4)}
    probs=[(cs[1][(i,)]+.5)/(len(train)+.5*s) for i in range(s)]
    assert max(abs(a-float(b)) for a,b in zip(probs,m['unigrams']))<1e-15
    cache={}
    def scoregram(g):
        if g not in cache:
            value=probs[g[-1]]
            for k in (2,3,4):
                tail=g[-k:];value=(cs[k][tail]+20*value)/(contexts[k][tail[:-1]]+20)
            cache[g]=math.log(value)
            a,b,c,d=g;assert abs(cache[g]-float(m['quad_scores'][((a*s+b)*s+c)*s+d]))<1e-12
        return cache[g]
    return values,probs,scoregram,cache

def validate(rows,key,m,probs,scoregram,claimed=None):
    decoded=tied_decode(rows,key,m['quad_scores'],m['size'],m['unigrams'])
    if claimed is not None:assert decoded['decoded']==claimed
    markov=0.;counter=collections.Counter()
    for raw,out in zip(rows,decoded['decoded']):
        assert len(raw)==len(out) and all(ch in key[2*c:2*c+2] for c,ch in zip(raw,out))
        grams=collections.Counter(tuple(out[t:t+4]) for t in range(len(out)-3))
        scalar=sum(n*scoregram(g) for g,n in grams.items())
        assert abs(scalar-backwards(raw,key,m['quad_scores'],m['size']))<1e-7
        markov+=scalar;counter.update(out)
    n=sum(counter.values());prior=-sum(c*math.log(c/(n*probs[ch])) for ch,c in counter.items())
    assert abs(markov-decoded['markov'])<1e-7 and abs(prior-decoded['prior'])<1e-7
    return decoded,markov+prior
