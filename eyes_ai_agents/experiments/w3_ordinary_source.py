from west_insertion_source_clock import *
from collections import Counter
import unicodedata
P=Path(__file__)
base=P.parent
files=[base.parent/'data/corpus.json',base/'book_source/resources/common.csv',base/'english_grimm_source/en_space.txt',base/'lumikki_rank_source/fi_space.normalized.txt',P,base/'west_insertion_source_clock.py']
data=json.loads(files[0].read_bytes())['full']
def sources(length=111):
    with files[1].open(encoding='utf-8-sig',newline='') as f:
        r=csv.reader(f);langs=next(r)[1:12];src={x:[] for x in langs}
        for i,row in enumerate(r):
            for lang,s in zip(langs,row[1:12]):
                if s:src[lang].append((i,s.replace(r'\n',' ')))
    for k,path in zip(['grimm_en','grimm_fi'],files[2:4]):src[k]=[(0,path.read_text(encoding='utf8'))]
    for k,fields in src.items():
        for spaces in (True,False):
            norm=[]
            for i,raw in fields:
                s=' '.join(''.join(c if c.isalpha() else ' ' for c in unicodedata.normalize('NFC',raw.lower())).split())
                if not spaces:s=s.replace(' ','')
                if len(s)>=length:norm.append((i,s))
            yield k,spaces,norm
def enc(s):
    d={}
    return np.array([d.setdefault(c,len(d)) for c in s],dtype=np.int64)
def con(y,n):return constraints([(range(111),range(111),y)],n)
@njit
def sift(text,edges,reads,length,offsets):
    res=[]
    for i in offsets:
        w=text[i:i+length]
        if w.max()>=83:
            unique=np.unique(w)
            if len(unique)>83:continue
            w=np.searchsorted(unique,w)
        if admissible(w,edges,reads):res.append(i)
    return np.array(res,dtype=np.int64)
def hunt(src,y,reverse=False,ab=False):
    a=con(y,70);b=con(y,111)
    counts=Counter();hits=[]
    for k,s in src:
        if reverse:s=s[::-1]
        z=enc(s);offsets=np.arange(len(s)-110,dtype=np.int64)
        counts['windows']+=len(offsets)
        if ab:
            u=offsets[z[offsets]==z[offsets+11]]
            counts['AA']+=len(u)
            v=u[(z[u+84]==z[u+95])&(z[u]!=z[u+84])]
            counts['AABB']+=len(v)
            counts['absent']+=sum(s[i]+s[i+84] not in s[i:i+111] for i in v)
        p=sift(z,*a,70,offsets)
        counts['prefix']+=len(p)
        if len(p):
            survivors=sift(z,*b,111,p)
            for i in survivors:hits.append([k,int(i),sha256(s[i:i+111].encode()).hexdigest()])
    return dict(counts=counts,hits=hits)
def main():
    rng=random.Random(2121);out=[]
    for lang,space,src in sources():
        if not src:continue
        # Plant in one field, search every offset of that same field. Preserve all duplicate placements.
        viable=[(k,s) for k,s in src if len(set(s[:111]))<=83]
        if not viable:viable=[(k,s) for k,s in src if any(len(set(s[i:i+111]))<=83 for i in range(len(s)-110))]
        assert viable
        controls=[]
        for lengths in [(83,),(37,23,23)]:
            k,s=rng.choice(viable)
            i=rng.randrange(len(s)-110)
            if len(set(s[i:i+111]))>83:i=next(j for j in range(len(s)-110) if len(set(s[j:j+111]))<=83)
            w=enc(s[i:i+111])
            y=plant(w,rng,lengths)[0]
            c=hunt([(k,s)],y)
            assert any(row[:2]==[k,i] for row in c['hits'])
            controls.append(dict(field=k,offset=i,cycles=lengths,hash=sha256(bytes(y)).hexdigest(),hits=len(c['hits']),texts=len({row[2] for row in c['hits']})))
        for reverse in [False,True]:
            v=hunt(src,data['W3'][13:],reverse,True)
            out.append(dict(lang=lang,space=space,reverse=reverse,controls=controls,**v))
            print(lang,space,reverse,dict(v['counts']),len(v['hits']),flush=True)
    P.with_suffix('.json').write_text(json.dumps(dict(records=out,seed=2121,coordinates='raw zero-based header inclusive W3[13:124) training [13:83) extension [83:124); source offsets after optional reversal',hashes={str(f.relative_to(base.parent)):sha256(f.read_bytes()).hexdigest() for f in files}),indent=1))
if __name__=='__main__':main()
