from phrase_edit import *
Q=Path(__file__)
def direct(words,rows):
    # All pairs of equal input substrings via return labels on every prefix.
    seen={}
    for p,r in zip(words,rows):
        assert len(p)==len(r)-1
        for i in range(len(p)):
            last={}
            for j in range(i,len(p)):
                code=last.get(r[1+j],i-1)-i
                if seen.setdefault(p[i:j+1],code)!=code:return False
                last[r[1+j]]=j
    return True
def valid(w,e,x,y,z,k):

    # General first site can begin before 25, so independently unite components by set substitution.
    a=list(range(103));b=list(range(103,221))

    eq=[(a[1:25],b[1:25]),(a[34:57],b[39:62]),(a[34:57],a[64:87]),(a[34:57],b[74:97])]
    for v,l in [(a,0),(b,5)]:
        for i,t in enumerate((y,z),1):eq.append((v[x:x+k+l],v[t+i*l:t+i*l+k+l]))
    ends=[1,x+k,y+k,z+k]
    for i,(l,r) in enumerate(zip(ends,[x,y,z,103])):eq.append((a[l:r],b[l+5*i:r+5*i]))
    rep=a+b
    for u,v in eq:
        assert len(u)==len(v)
        for i,j in zip(u,v):
            old,new=rep[j],rep[i]
            if old!=new:rep=[new if t==old else t for t in rep]
    if rep[25]==rep[128]:return False
    return direct([tuple(rep[1:103]),tuple(rep[104:])],[w,e])
w,e,z=[D[k]for k in ('W1','E2','E1')]
if __name__=='__main__':
    ok=[];count=0
    for k in range(8):
        for i,j,u in itertools.product(range(25-k,26),range(57,65-k),range(87,104-k)):
            count+=1
            if valid(w,e,i,j,u,k):ok.append((i,j,u,k))
    print(count,ok,flush=True)
    assert count==1620 and ok==[(25,57,87,4)]
    p=merges(103,118,links(103,34,57,[(25,4),(57,4),(87,4)],True))
    live=[]
    for i in range(23):
        mid=p[34:57];mid[i]=999
        tail=[400,401]
        b=p[1:25]+[501,502,503,504]+p[29:34]+mid+tail+p[61:64]+mid+tail+p[91:103]
        fits=direct([tuple(p[1:103]),tuple(p[104:]),tuple(b)],[w,e,z])
        if fits:live.append([34+i,62+i,b[36:49]==p[37:50]])
    print(live)
    Q.with_suffix('.json').write_text(json.dumps(dict(hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest()for f in [C,P,Q]},coordinates='raw zero-based, omit header at zero, raw indices unchanged',count=count,ok=ok,edits=live))+'\n')

