"""Screen text windows by the state count needed for repeated input words."""
from collections import Counter,defaultdict
import csv,hashlib,json,re,random
from pathlib import Path
here=Path(__file__).resolve().parent
src=here.parent/'data/corpus.json'
book=here/'book_source/resources/common.csv'
control=here/'english_grimm_source/en_text.txt'
rows=json.loads(src.read_bytes())['full']
tracks=[rows[n][s:s+30] for n,s in [('E4',68),('E5',69),('W4',71)]]
def normalize(text,space):
    return (' ' if space else '').join(re.findall('[a-z]+',text.lower().replace(r'\n',' ')))
def make_masks(outputs):
    # A larger input word repeats only if its first symbol repeats. For the
    # exact bound include every length, including overlapping occurrences.
    result=[]
    for k in range(1,31):
        codes={}
        masks=[]
        for i in range(31-k):
            mask=0
            for t in outputs:
                v=tuple(t[i:i+k])
                mask|=1<<codes.setdefault(v,len(codes))
            masks.append(mask)
        result.append(masks)
    return result

def bound(w,masks):
    best=0
    for k,ms in enumerate(masks,1):
        seen={}
        for i,m in enumerate(ms):
            word=w[i:i+k]
            seen[word]=seen.get(word,0)|m
        best=max(best,max(m.bit_count() for m in seen.values()))
        # Once all inputs of this length are unique, longer ones are unique.
        if len(seen)==len(ms):break
    return best
def run():
    rng=random.Random(1441)
    abc='abcde'
    trans=[rng.sample(range(6),6) for _ in abc]
    # Unique output per (state,input) allows both forward and backward audits.
    w='abccabdcaabddcababbaabcdadcdab'
    plant=[]
    for s in (0,1,2):
        track=[]
        for ch in w:
            j=abc.index(ch)
            track.append(5*s+j)
            s=trans[j][s]
        plant.append(track)
    assert bound(w,make_masks(plant))<=6
    with book.open(encoding='utf-8-sig',newline='') as f:
        texts=[(r[0],r[1]) for r in csv.reader(f) if r and r[0].startswith('bookdesc') and len(r)>1]
    masks=make_masks(tracks)
    result={}
    for space in (False,True):
        prose=normalize(control.read_text(encoding='utf8'),space)
        for group in ('book','reversed','prose'):
            hist=Counter()
            best=999
            examples=[]
            for j,(name,text) in enumerate(texts):
                s=normalize(text,space)
                if group=='reversed':s=s[::-1]
                if group=='prose':
                    a=random.Random(144100+j).randrange(len(prose)-len(s)+1)
                    s=prose[a:a+len(s)]
                for start in range(len(s)-29):
                    w=s[start:start+30]
                    b=bound(w,masks)
                    hist[b]+=1
                    if b<best:
                        best=b
                        examples=[]
                    if b==best:
                        examples.append(dict(entry=name,offset=start,word=w))
            result[str((space,group))]=dict(hist=hist,best=best,examples=examples)
            print(space,group,sum(hist.values()),best,len(examples),sum(v for k,v in hist.items() if k<=6))
    result['hashes']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,book,control,Path(__file__))}
    result['coords']='full raw0 E4[68:98), E5[69:99), W4[71:101); candidate offsets start at zero after normalization within each entry'
    (here/'triple_book_screen.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':run()
