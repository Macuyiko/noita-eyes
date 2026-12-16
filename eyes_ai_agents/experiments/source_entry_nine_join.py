"""Require one joint plaintext opening for all nine bodies and both header classes."""
import csv,hashlib,itertools,json,random
from functools import lru_cache
from pathlib import Path
from source_entry_class_returns import ROOT,evaluate,possible,normalize,literal

def lcp(x,y):
    return next((i for i,(a,b) in enumerate(zip(x,y)) if a!=b),min(len(x),len(y)))

def search(fields,rows,budget=20000):
    names=list(rows)
    groups=[('E1','W1','E2'),('E4','W4','E5')]
    hits=[]
    for group in groups:
        ct=[rows[n] for n in group]
        fork=lcp(ct[0],ct[1])
        assert all(lcp(x,y)==fork for x,y in itertools.combinations(ct,2))
        keep=[]
        for pair in evaluate(fields,ct,fork,True):
            v=[(group[i],w) for i,w in pair]
            if possible([w for n,w in v],[rows[n] for n,w in v]):keep.append(v)
        hits.append(keep)
    @lru_cache(None)
    def candidates(prefix,n):
        pool=set()
        for field in fields:
            i=field.find(prefix)
            while i>=0 and i+n<=len(field):
                pool.add(field[i:i+n]);i=field.find(prefix,i+1)
        return sorted(pool)
    def consistent(sel):
        mapping={};inv={};bad=set()
        for (u,x,a),(v,y,b) in itertools.combinations(sel,2):
            c,d=rows[u],rows[v]
            k=lcp(x,y)
            if a==b:
                if lcp(c,d)!=k:return False
            else:
                if a:c,d=d,c
                for l,r in zip(c[:k],d[:k]):
                    if mapping.setdefault(l,r)!=r or inv.setdefault(r,l)!=l:return False
                if k<min(len(c),len(d)):bad.add((c[k],d[k]))
        return all(mapping.get(l)!=r for l,r in bad)
    nodes=0;deep=0
    def visit(sel):
        nonlocal nodes,deep
        nodes+=1
        if nodes>budget:raise TimeoutError
        deep=max(deep,len(sel))
        if not consistent(sel):return None
        if len(sel)==9:return sel
        used={n for n,_,_ in sel}
        best=None
        for n in names:
            if n in used:continue
            opts=[]
            for g in (0,1):
                matched=[(lcp(rows[n],rows[v]),w) for v,w,h in sel if h==g]
                k,ref=max(matched,default=(0,''))
                for word in candidates(ref[:k],len(rows[n])):
                    rec=(n,word,g)
                    if consistent(sel+[rec]):opts.append(rec)
            if not opts:return None
            if best is None or len(opts)<len(best):best=opts
        for rec in best:
            full=sel+[rec]
            if possible([w for n,w,g in full],[rows[n] for n,w,g in full],2):
                result=visit(full)
                if result:return result
        return None
    status='excluded';example=None
    try:
        for gp,gq in itertools.product(*hits):
            four=gp+gq
            if not possible([w for n,w in four],[rows[n] for n,w in four]):continue
            for g in (0,1):
                result=visit([(n,w,0) for n,w in gp]+[(n,w,g) for n,w in gq])
                if result:
                    example=result;status='compatible';break
            if example:break
    except TimeoutError:status='capped'
    return dict(status=status,nodes=nodes,max_tested=deep,example=example)

def main():
    source=ROOT/'data/corpus.json';r={n:v[1:] for n,v in json.loads(source.read_text())['full'].items()}
    book=ROOT/'experiments/book_source/resources/common.csv'
    with book.open(encoding='utf-8-sig',newline='') as f:
        reader=csv.reader(f);langs=next(reader)[1:12];fields=list(reader)
    prev=Path(__file__).with_name('source_entry_class_returns.json')
    old=json.loads(prev.read_text())['results'];out={}
    for col,lang in enumerate(langs,1):
        for mode,normal in [('letters',lambda x:normalize(x,False)),('spaces',lambda x:normalize(x,True)),('literal',literal)]:
            k=lang+'/'+mode
            pool=[normal(v[col]) for v in fields if len(v)>col]
            out[k]=[search(p,r) if old[k][i]['joint'] else dict(status='excluded_before_join') for i,p in enumerate((pool,[v[::-1] for v in pool]))]
    for i in (0,1):print(i,[(k,v[i]['status'],v[i].get('nodes')) for k,v in out.items() if old[k][i]['joint']])
    # Plant different header rows, with body letters using identity; unique
    # header heads outside body alphabet. PT copies and CT forks built in pairs.
    rng=random.Random(19232)
    alphabet=list(range(24));root=rng.sample(range(83),83)
    w0=rng.choices(alphabet,k=24);w1=w0[:2]+[(w0[2]+1)%24]+rng.choices(alphabet,k=17)
    pages=[];cts={}
    for i,(n,orig) in enumerate(r.items()):
        g=0 if i in (0,1,6,7) else 1
        prefix=w0 if i<3 else w1
        raw=prefix+[i]+rng.choices(alphabet,k=len(orig)-len(prefix)-1)
        heads=[24*g+j for j in raw]
        deck=root[:]
        if g:
            for j in alphabet:deck[j],deck[j+24]=deck[j+24],deck[j]
        pages.append(''.join(chr(256+j) for j in heads))
        cts[n]=[deck[j] for j in heads]
    planted=search(pages,cts);assert planted['status']=='compatible',planted
    path=Path(__file__)
    path.with_suffix('.json').write_text(json.dumps(dict(results=out,plant=planted,plant_key=hashlib.sha256(bytes(root+[0,0,1,1,1,1,0,0,1])).hexdigest(),coordinates='All nine raw1:end bodies after encrypted raw0. Independent within-field starts, two entry states, common label bijection between entry states, arbitrary binary letter classes. Necessary only.',hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in (path,source,book,prev,path.with_name('source_entry_class_returns.py'))})))
if __name__=='__main__':main()
