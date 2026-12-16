from next_pair import *
V=Path(__file__)
def run(idx):
    x=src[idx];old=x['key'][0];i=old.index(18)
    hits=[];ct=Counter()
    for c in range(83):
        j=old.index(c);new=old.copy();new[i],new[j]=new[j],new[i]
        # forced heads on the initial rotation
        pre={};valid=True
        for k,r in D.items():
            stop=min([ends[k]]+[t for l,t in x['job'][1] if l==k])
            for t in range(stop):
                h=pre[k,t]=(new.index(r[t])-t)%83
                if not h:valid=False
            if stop<ends[k] and new.index(r[stop])!=stop:valid=False
        H=set(pre.values())|{0}
        if len(H)>37 or any(h and h-1 in H for h in H) or any(pre[u]!=pre[v] for u,v in eq if u in pre and v in pre):valid=False
        if not valid:ct['local']+=1;continue
        x['key'][0]=new
        s,ask=build(idx)
        r=ask(dict(W3=18,E4=18))
        s.delete();ct[r['status']]+=1
        if r['status']=='True':hits.append([c,r])
    x['key'][0]=old
    print(idx,ct,[c for c,r in hits],flush=True)
    return dict(idx=idx,counts=ct,hits=hits)
if __name__=='__main__':
    with ProcessPoolExecutor(3) as ex:rec=list(ex.map(run,range(3)))
    V.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in (P,C,J,V)},coordinates='raw zero-based header inclusive W1 E2 full, E1 [0,50), others [0,25). Shared W3 and E4 raw25=18, 83 trades incl identity per root.',cap=30000,results=rec))+'\n')
