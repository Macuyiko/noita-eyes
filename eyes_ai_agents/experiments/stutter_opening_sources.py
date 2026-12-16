"""Find full source windows admitting all possible internal stutter edits."""
import csv
import hashlib
import itertools
import json
import unicodedata
from collections import defaultdict, Counter
from pathlib import Path

HERE=Path(__file__).parent
SHIFTS=(-2,-1,0,1,2)


def normalize(s,spaces):
    s=unicodedata.normalize('NFC',s.replace(r'\n',' ').casefold())
    return ' '.join(''.join(c if c.isalpha() else ' ' for c in s).split()) if spaces else ''.join(c for c in s if c.isalpha())


def literal(s):
    return ' '.join(unicodedata.normalize('NFC',s.replace(r'\n',' ')).split())


def close(fields,n,pair):
    # Keep four preceding characters plus every definitely shared cell of the
    # stutter. Score the omitted leading characters only after the join.
    by=masks(pair,0)
    first=min(map(min,by))
    omitted=first-5
    maybe=set.union(*(set(v) for v in by))
    spans=[]
    for i in range(omitted,n):
        if i+1 in maybe:continue
        if spans and i==spans[-1][1]:spans[-1]=(spans[-1][0],i+1)
        else:spans.append((i,i+1))
    grouped=defaultdict(list)
    best=-1
    example=None
    minimal=min(by,key=len)
    best_min=-1
    example_min=None
    seen=set()
    for label,field in fields:
        for i in range(-omitted,len(field)-n+1):
            w='\0'*max(0,-i)+field[max(0,i):i+n]
            if w in seen:continue
            seen.add(w)
            sig=tuple(w[a:b] for a,b in spans)
            bucket=grouped[sig]
            for other,lab,pos in bucket:
                pat=frozenset(j for j in maybe if w[j-1]!=other[j-1])
                if pat not in by:continue
                left=4
                for j in range(omitted-1,max(0,-i,-pos)-1,-1):
                    if w[j]!=other[j]:break
                    left+=1
                if left>best:
                    best=left
                    example=dict(words=[other,w],places=[[lab,pos],[label,i]],edits=sorted(pat))
                if pat==minimal and left>best_min:
                    best_min=left
                    example_min=dict(words=[other,w],places=[[lab,pos],[label,i]],edits=sorted(pat))
            bucket.append((w,label,i))
    return dict(best=best,example=example,bestMinimum=best_min,minimumExample=example_min)


def masks(pair,shift):
    bursts,singles=([(25,28),(33,36)],[]) if pair=='E1/W1' else ([(21,24)],[28])
    required=set(singles)
    optional=set()
    for l,r in bursts:
        required.update((l,r))
        optional.update(range(l+1,r))
    return {frozenset(x+shift for x in required|set(sub)) for n in range(len(optional)+1)
            for sub in itertools.combinations(optional,n)}


def scan(fields,n,pair):
    by={pat:s for s in SHIFTS for pat in masks(pair,s)}
    anchor=min(map(min,by))-1
    windows={}
    total=0
    for label,seq in fields:
        for i in range(len(seq)-n+1):
            total+=1
            w=seq[i:i+n]
            if w not in windows:windows[w]=(label,i)
    # Equal anchors only. Keep the much larger singleton population out of lists.
    first={}
    repeated=defaultdict(list)
    for w in windows:
        k=w[:anchor]
        if k not in first:first[k]=w
        else:repeated[k].append(w)
    counts=Counter()
    hits=[]
    for k,rest in repeated.items():
        for a,b in itertools.combinations([first[k],*rest],2):
            pat=frozenset(i for i,(x,y) in enumerate(zip(a[anchor:],b[anchor:]),1+anchor) if x!=y)
            if pat in by:
                s=by[pat]
                counts[s]+=1
                if s==0:hits.append(dict(words=[a,b],places=[windows[a],windows[b]],edits=sorted(pat)))
    return dict(windows=total,distinct=len(windows),counts=[counts[s] for s in SHIFTS],hits=hits)


def main():
    corpus=HERE.parent/'data/corpus.json'
    ct=json.loads(corpus.read_bytes())['full']
    for l,r,n,diff in [('E1','W1',49,{25,26,27,28,33,34,35,36}),('E4','E5',31,{21,22,23,24,28})]:
        assert {i for i in range(1,n+1) if ct[l][i]!=ct[r][i]}==diff
        for s in SHIFTS:
            for pat in masks(l+'/'+r,s):
                a='a'*n
                b=''.join('b' if i in pat else 'a' for i in range(1,n+1))
                counts=scan([('a',a),('b',b)],n,l+'/'+r)['counts']
                assert counts[SHIFTS.index(s)]==sum(counts)==1
    loc=HERE/'book_source/resources/common.csv'
    files=[Path(__file__),loc,corpus]
    with loc.open(encoding='utf-8-sig',newline='') as f:
        reader=csv.reader(f)
        langs=next(reader)[1:12]
        strings=list(reader)
    assert langs==['en','ru','pt-br','es-es','de','fr-fr','it','pl','zh-cn','jp','ko']
    out={}
    kalevala=HERE/'kalevala_source/resources/text.bin'
    files.append(kalevala)
    kalevala_raw=kalevala.read_text(encoding='utf-8-sig')
    for profile in ('letters','space','literal'):
        convert=literal if profile=='literal' else lambda s:normalize(s,profile=='space')
        grimm=HERE/'english_grimm_source'/('raw_2591.txt' if profile=='literal' else 'en_'+profile+'.txt')
        files.append(grimm)
        s=grimm.read_text(encoding='utf-8-sig').strip()
        sources={'grimm':[('grimm',literal(s) if profile=='literal' else s)],
                 'kalevala':[('Crawford',convert(kalevala_raw))]}
        for j,lang in enumerate(langs,1):
            sources[lang]=[(r[0],convert(r[j])) for r in strings if len(r)>j and r[j]]
        for name,fields in sources.items():
            rec={k:scan(fields,n,k) for k,n in [('E1/W1',49),('E4/E5',31)]}
            for k,n in [('E1/W1',49),('E4/E5',31)]:
                rec[k]['close']=close(fields,n,k)
                texts=dict(fields)
                for which in ['example','minimumExample']:
                    hit=rec[k]['close'][which]
                    if hit:
                        hit['nextCharacters']=[texts[lab][i+n:i+n+1] for lab,i in hit['places']]
            out[name+'_'+profile]=rec
            print(name,profile,[r['counts'] for r in rec.values()],flush=True)
    data=dict(records=out,shifts=SHIFTS,frame='raw1 inclusive, E1/W1 through raw49, E4/E5 through raw31; source offsets normalized, same-language within-field windows; retrospective',
              hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
    Path(__file__).with_suffix('.json').write_text(json.dumps(data,ensure_ascii=False),encoding='utf-8')


if __name__=='__main__':main()
