from body_single_break_source import *
from collections import defaultdict
P=Path(__file__)
def components(w,y,cut):
    g=defaultdict(list);last={}
    for i,c in enumerate(y):
        x=(i>=cut,c)
        if x in last:
            j=last[x]
            g[w[i]].append((w[j],i-j));g[w[j]].append((w[i],j-i))
        last[x]=i
    seen=set();pieces=[]
    for a in sorted(set(w)):
        if a in seen:continue
        d={a:0};q=[a]
        for x in q:
            for z,t in g[x]:
                h=(d[x]+t)%83
                if z not in d:d[z]=h;q.append(z)
                if d[z]!=h:return
        if len(set(d.values()))!=len(d):return
        seen.update(q)
        loc=[{},{}]
        for i,c in enumerate(w):
            if c in d:
                u=(d[c]+i)%83
                if loc[i>=cut].setdefault(u,y[i])!=y[i]:return
        pieces.append((d,*loc))
    return pieces
def main():
    v=base/'w3_ordinary_source.json';w3=json.loads(v.read_text())['records']
    src={(k,t):dict(fs) for k,t,fs in sources(98)}
    def word(k,t,rev,idx,a,n):
        s=src[k,t][idx];s=s[::-1] if rev else s
        return s[a:a+n]
    sizes=[];allcounts=Counter()
    for x in w3:
        allcounts.update(x['counts'])
        for idx,i,h in x['hits']:
            s=word(x['lang'],x['space'],x['reverse'],idx,i,111)
            assert sha256(s.encode()).hexdigest()==h
            sizes.append(len(set(s)))
            assert s[0]!=s[11] or s[84]!=s[95] or s[0]==s[84] or s[0]+s[84] in s
    print('W3',allcounts,len(sizes),min(sizes),max(sizes),flush=True)
    file=base/'body_single_break_source.json'
    if not file.exists():return
    records=json.loads(file.read_text())['records']
    counts=defaultdict(Counter);mins={};rare=[];n=0
    for x in records:
        k=x['panel'];y=data[k][1:]
        ct=counts[k];ct['windows']+=x['counts'][0];ct['rank_pass']+=x['counts'][3]
        f=src[x['language'],x['spaces']]
        assert sum(max(0,len(s)-len(y)+1) for s in f.values())==x['counts'][0]
        seen=set()
        for idx,i,cut in x['possible']:
            if (idx,i) in seen:continue
            s=word(x['language'],x['spaces'],x['reverse'],idx,i,len(y))
            if n<100:assert oracle(s,y,cut)
            n+=1
            if len(set(s))>83:raise AssertionError
            if not components(s,y,cut):continue
            seen.add((idx,i))
            ct['origin_pass']+=1
            mins[k]=min(mins.get(k,1000),len(set(s)))
            if len(set(s))<=42:
                ct['small']+=1
                rare.append([x['language'],x['spaces'],x['reverse'],idx,i,k,cut,len(set(s)),sha256(s.encode()).hexdigest()])
    print('body',dict(counts),mins,len(rare),rare[:3])
    paths=files+[P,file,file.with_suffix('.py'),v]
    P.with_suffix('.json').write_text(json.dumps(dict(records=counts,minimum=mins,small=rare,w3_counts=allcounts,w3_distinct=sizes,coordinates='raw zero-based header inclusive, body [1:end). Cut is number of body reads before fresh deck. Source offset in oriented normalized field.',hashes={str(p.relative_to(base.parent)):sha256(p.read_bytes()).hexdigest() for p in paths}),indent=1))
if __name__=='__main__':main()
