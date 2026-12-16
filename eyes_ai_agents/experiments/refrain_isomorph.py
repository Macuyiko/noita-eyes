"""Check all equal plaintext substrings for inconsistent ciphertext endpoint equalities."""
import hashlib
import itertools
import json
import random
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAMES = ('E1','W1','E2')


def repeats(row):
    return [(i,j+1) for j,v in enumerate(row) for i in range(j) if row[i]==v]


def conflict(words,ct):
    # Every failure of a partial bijection contains an equal pair on one side.
    for a,row in enumerate(ct):
        for i,end in repeats(row):
            word=words[a][i:end]
            for b,text in enumerate(words):
                at=text.find(word)
                while at>=0:
                    if ct[b][at]!=ct[b][at+len(word)-1]:
                        return (a,i,end,b,at)
                    at=text.find(word,at+1)
    return None


def enumerate_triples(groups,text,ct):
    lengths=list(map(len,ct))
    pairs=list(map(repeats,ct))
    @lru_cache(2048)
    def signature(a,pos):
        word=text[pos:pos+lengths[a]]
        return [(word[i:j],i,j) for i,j in pairs[a]]
    def directed(a,i,b,j):
        segment=text[j:j+lengths[b]]
        for word,_,_ in signature(a,i):
            off=segment.find(word)
            while off>=0:
                if ct[b][off]!=ct[b][off+len(word)-1]:
                    return False
                off=segment.find(word,off+1)
        return True
    totals=Counter()
    hits={}
    for word,starts in groups.items():
        valid=[[i for i in starts if len(text)-i>=n] for n in lengths]
        ok={}
        for a,b in itertools.combinations_with_replacement(range(3),2):
            for i in valid[a]:
                for j in ([i] if a==b else valid[b]):
                    ok[a,i,b,j]=directed(a,i,b,j) and directed(b,j,a,i)
        for triple in itertools.product(*valid):
            if len(set(triple))<3:
                continue
            totals['examined']+=1
            if all(ok[a,triple[a],b,triple[b]] for a,b in itertools.combinations_with_replacement(range(3),2)):
                hits.setdefault(word,[]).append(triple)
    return dict(counts=dict(totals),survivors=hits)


def candidate_groups(text,minlen):
    counts=Counter(text[i:i+24] for i in range(len(text)-minlen+1))
    groups=defaultdict(list)
    for i in range(len(text)-minlen+1):
        w=text[i:i+24]
        if counts[w]>=3:
            groups[w].append(i)
    return groups


def encode(rows,rng):
    alphabet=sorted(set(''.join(rows)))
    classes=[rng.randrange(3) for _ in alphabet]
    shuffles=[rng.sample(range(83),83) for _ in range(3)]
    out=[]
    for row in rows:
        deck=rng.sample(range(83),83)
        encrypted=[]
        for c in row:
            i=alphabet.index(c)
            encrypted.append(deck[i])
            deck=[deck[j] for j in shuffles[classes[i]]]
        out.append(encrypted)
    return out


if __name__=='__main__':
    cp=ROOT/'data/corpus.json'
    rows=json.loads(cp.read_text())['full']
    assert sum(map(len,rows.values()))==1036
    ct=[rows[n][1:] for n in NAMES]
    lengths=list(map(len,ct))
    rng=random.Random(1400)
    # Same start for any two panels contradicts at least one endpoint equality.
    same_start={}
    for a,b in itertools.combinations(range(3),2):
        m=min(lengths[a],lengths[b])
        cert=next(
            (i,j) for j in range(m) for i in range(j) if (ct[a][i]==ct[a][j])!=(ct[b][i]==ct[b][j]))
        same_start[f'{NAMES[a]}/{NAMES[b]}']=cert
    hashes={}
    results={}
    def digest(p):
        hashes[str(p.relative_to(ROOT))]=hashlib.sha256(p.read_bytes()).hexdigest()
    for p in (cp,Path(__file__).resolve()):
        digest(p)
    for mode in ('fi_letters','fi_space'):
        p=ROOT/'experiments/lumikki_rank_source'/(mode+'.normalized.txt')
        digest(p)
        text=p.read_text(encoding='utf8')
        groups=candidate_groups(text,min(lengths))
        # Plant real source refrains into independent decks under shared random rows.
        controls=[]
        possible=[(w,x) for w,x in groups.items() if len([i for i in x if i+max(lengths)<=len(text)])>=3]
        for w,starts in rng.sample(possible,12):
            loc=rng.sample([i for i in starts if i+max(lengths)<=len(text)],3)
            words=[text[i:i+n] for i,n in zip(loc,lengths)]
            c=encode(words,rng)
            got=enumerate_triples({w:starts},text,c)
            assert tuple(loc) in got['survivors'][w] and conflict(words,c) is None
            controls.append(loc)
        found=enumerate_triples(groups,text,ct)
        # Keep source, literal openings and the simultaneous stutter region intact.
        # Rotate only the tail of each panel by its own prespecified amount.
        alt=[r[:49]+r[49+k:]+r[49:49+k] for r,k in zip(ct,(7,11,13))]
        sensitivity=enumerate_triples(groups,text,alt)
        results[mode]=dict(groups=len(groups),plants=controls,target=found,tail_control=sensitivity)
        print(mode,len(groups),found['counts'],len(found['survivors']),sum(map(len,found['survivors'].values())),len(sensitivity['survivors']),flush=True)
    out=dict(coords='body offsets zero-based: add one for raw panel coordinates; source offsets zero-based',
             exposure='retrospective; controls descriptive',same_start_conflicts=same_start,seed=1400,hashes=hashes,results=results)
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))
