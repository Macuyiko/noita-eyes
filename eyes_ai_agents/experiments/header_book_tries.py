"""Header-corrected prefix tries versus arbitrary within-field book passages."""
import csv
import hashlib
import io
import itertools
import json
import random
import sys
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
from naugam_normalized_prefixes import ROOT
sys.path.insert(0,str(Path(__file__).with_name('book_passage_prefix')))
from run import normalize


def signature(words):
    out={}
    for (n,a),(m,b) in itertools.combinations(words.items(),2):
        out[n,m]=next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
    return out


def search(words,pool,lengths):
    names=tuple(words)
    sig=signature(words)
    depth=1+max(sig.values())
    assert all(len(w)>=depth for w in words.values())
    # A source offset may serve any panel for which the entire body fits.
    indexes=[defaultdict(dict) for _ in range(depth+1)]
    for field,text in pool.items():
        for start in range(max(0,len(text)-min(lengths.values())+1)):
            for d in range(depth+1):
                prefix=text[start:start+d]
                previous=indexes[d][prefix].get(field)
                if previous is None or start<previous:indexes[d][prefix][field]=start
    @lru_cache(None)
    def visit(members,prefix):
        d=len(prefix)
        if len(members)==1:
            n=members[0]
            for f,s in indexes[d][prefix].items():
                if s+lengths[n]<=len(pool[f]):return ((n,f,s),)
            return ()
        if not indexes[d].get(prefix):return ()
        branches=defaultdict(list)
        for n in members:branches[words[n][d]].append(n)
        children=source_children.get(prefix,())
        if len(children)<len(branches):return ()
        options=[]
        for branch in branches.values():
            choices=[(ch,w) for ch in children if (w:=visit(tuple(branch),prefix+ch))]
            if not choices:return ()
            options.append(choices)
        options.sort(key=len)
        def assign(i,used,path):
            if i==len(options):return path
            for ch,w in options[i]:
                if ch not in used:
                    answer=assign(i+1,used|{ch},path+w)
                    if answer:return answer
            return ()
        return assign(0,set(),())
    source_children=defaultdict(list)
    for d in range(1,depth+1):
        for prefix in indexes[d]:source_children[prefix[:-1]].append(prefix[-1])
    fit=visit(names,'')
    if fit:
        chosen={n:pool[f][s:s+lengths[n]] for n,f,s in fit}
        assert signature({n:chosen[n] for n in names})==sig
    return dict(status='compatible' if fit else 'excluded',starts=fit,depth=depth,
                eligible_offsets=sum(max(0,len(t)-min(lengths.values())+1) for t in pool.values()))


def corrected(rows,w):
    root=w['root'];D=w['D']
    pairs={n:root[(root.index(r[0])+D)%len(root)] for n,r in rows.items()}
    words={n:[(pairs[n] if c==r[0] else r[0] if c==pairs[n] else c) for c in r[1:]] for n,r in rows.items()}
    return words,pairs


def label_join(heads,pool,lengths):
    # Each table is the set of six-character windows eligible for one panel.
    tables={}
    for n,word in heads.items():
        local={}
        for f,text in pool.items():
            for i in range(len(text)-lengths[n]+1):
                gram=text[i:i+len(word)]
                if gram in local:continue
                mapping=dict(zip(word,gram))
                if len(set(mapping.values()))==len(mapping) and all(mapping[h]==c for h,c in zip(word,gram)):
                    local[gram]=(f,i)
        tables[n]=local

    @lru_cache(None)
    def index(n,positions):
        buckets=defaultdict(list)
        for gram in tables[n]:buckets[tuple(gram[j] for j in positions)].append(gram)
        return buckets
    def solve(names,mapping):
        if not names:return {}
        options=[]
        for n in names:
            pos=tuple(i for i,h in enumerate(heads[n]) if h in mapping)
            grams=index(n,pos).get(tuple(mapping[heads[n][j]] for j in pos),())
            if not grams:return None
            options.append((len(grams),n,grams))
        _,n,grams=min(options)
        for gram in grams:
            extended=mapping|dict(zip(heads[n],gram))
            if len(set(extended.values()))!=len(extended):continue
            rest=solve(names-{n},extended)
            if rest is not None:return rest|{n:tables[n][gram]}
        return None
    names=tuple(heads)
    # First failing subset suffices to exclude a joint fit. Search in size order.
    for size in range(1,len(names)+1):
        for subset in itertools.combinations(names,size):
            fit=solve(set(subset),{})
            if fit is None:return dict(status='excluded',minimum_subset=subset)
    return dict(status='compatible',starts=fit)


if __name__=='__main__':
    source=ROOT/'data/corpus.json'
    prior=Path(__file__).with_name('naugam_normalized_prefixes.json')
    books=ROOT/'experiments/book_source/resources/common.csv'
    rows=json.loads(source.read_bytes())['full']
    lengths={n:len(r)-1 for n,r in rows.items()}
    reader=csv.reader(io.StringIO(books.read_bytes().decode('utf-8-sig'),newline=''))
    col=next(reader).index('en')
    fields={r[0]:r[col] for r in reader if r and ('book' in r[0].lower() or 'tablet' in r[0].lower())}
    assert len(fields)==63
    out={}
    for name,value in json.loads(prior.read_bytes())['joint'].items():
        words,pairs=corrected(rows,value['witness'])
        sig=signature(words)
        rng=random.Random(37)
        # Permute the outgoing alphabet independently at each reached trie node.
        maps={};plant={}
        for n,word in words.items():
            text=[];prefix=()
            for c in word:
                mapping=maps.setdefault(prefix,{})
                if c not in mapping:mapping[c]=rng.choice(sorted(set('abcdefghijklmnopqrstuvwxyz')-set(mapping.values())))
                text.append(mapping[c]);prefix+= (c,)
            plant[n]=''.join(text)
        assert search(words,plant,lengths)['status']=='compatible'
        head_words={n:w[1:] for n,w in value['witness']['heads'].items()}
        alphabet={h:chr(0x400+h) for w in head_words.values() for h in w}
        labeled={n:''.join(alphabet[h] for h in w)+plant[n][len(w):] for n,w in head_words.items()}
        assert label_join(head_words,labeled,lengths)['status']=='compatible'
        out[name]=dict(partners=pairs,signature={str(k):v for k,v in sig.items()},profiles={})
        for mode in ('letters','space','printable'):
            pool={f:normalize(t,mode) for f,t in fields.items()}
            out[name]['profiles'][mode]={}
            for direction,p in [('forward',pool),('reversed',{f:t[::-1] for f,t in pool.items()})]:
                result=search(words,p,lengths)
                print(name,mode,direction,result['status'],result['depth'],flush=True)
                if result['status']=='compatible':
                    heads={n:w[1:] for n,w in value['witness']['heads'].items()}
                    result['fixed_head_join']=label_join(heads,p,lengths)
                    if name=='separated' and mode=='letters' and direction=='forward':
                        assert heads['E2']==heads['W1'][:3]+heads['E1'][3:]
                        grams={n:{t[i:i+6] for t in p.values() for i in range(len(t)-lengths[n]+1) if len(set(t[i:i+6]))==6} for n in ('E1','W1','E2')}
                        buckets=defaultdict(list)
                        for b in grams['W1']:buckets[b[:2]+b[4:]].append(b)
                        predictions=[b[:3]+a[3:] for a in grams['E1'] for b in buckets[a[:2]+a[4:]] if len(set(a+b))==8]
                        result['E2_recombination']=dict(ordered_pairs=len(predictions),distinct=len(set(predictions)),eligible_E2_hits=sorted(set(predictions)&grams['E2']))
                    print('  consistent letter map',result['fixed_head_join'],flush=True)
                out[name]['profiles'][mode][direction]=result
    path=Path(__file__)
    path.with_suffix('.json').write_text(json.dumps(dict(result=out,frame='actual raw body [1,end), source offsets normalized, reset before raw0',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,prior,books,path,Path(__file__).with_name('book_passage_prefix')/'run.py')})))
