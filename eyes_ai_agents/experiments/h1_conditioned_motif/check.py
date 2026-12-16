from run import *
def brute(row,a,b):
    out=[]
    for l in range(a+1):
        for e in range(a+9,len(row)-(b-a)+1):
            x=row[l:e];y=row[l+b-a:e+b-a]
            if pattern(x)==pattern(y):
                out.append((len(x)-len(set(x))-3,l,e))
    return max(out,default=(-1,0,0))
def audit():
    rng=random.Random(1027)
    trials=0
    actual={}
    for n,r in ROWS.items():
        ab=anchors(r)
        if len(ab)!=2:continue
        actual[n]=brute(r,*ab)
        assert actual[n][0]==score(r,*ab)
        for t in range(30):
            y=r.copy()
            for _ in range(8):
                i,j=rng.sample(range(len(y)),2)
                y[i],y[j]=y[j],y[i]
            assert brute(y,*ab)[0]==score(y,*ab)
            trials+=1
    # Known pair of seed intervals with three additional repeats in the flanks.
    seed=[20,21,22,23,24,22,25,20,24]
    assert pattern(seed)==MOTIF
    x=[31,32,*seed,32,31,20]
    synthetic=x+[82]*4+[v+35 for v in x]
    assert brute(synthetic,2,len(x)+6)[0]==score(synthetic,2,len(x)+6)>=3
    h=ROWS['E2']
    pairs=[(i,j) for i,j in combinations(range(32),2) if h[39+i]==h[39+j]]
    assert pairs==[(i,j) for i,j in combinations(range(32),2) if h[74+i]==h[74+j]]
    assert sum(j-i>10 for i,j in pairs)==1
    r=json.loads((HERE/'result.json').read_text())
    totals={}
    for k,case in r['cases'].items():
        totals[k]={n:sum(count for score,count in hist.items() if int(score)>=3) for n,hist in case['hist'].items()}
        assert all(sum(hist.values())==10000 for hist in case['hist'].values())
    lengths=json.loads((HERE/'length.json').read_text())
    joint={}
    for k,case in lengths.items():
        joint[k]={}
        for n,h in case['hist'].items():
            assert sum(h.values())==10000
            assert sum(c for length,c in h.items() if int(length)>0)==totals[k][n]
            joint[k][n]=sum(c for length,c in h.items() if int(length)>=32)
    assert [joint[k]['max'] for k in ['1-0','4-0','1-10','4-10']]==[2,1,175,2023]
    output=dict(length_totals=joint,length_sha256=hashlib.sha256((HERE/'length.json').read_bytes()).hexdigest(),actual=actual,repeats=pairs,totals=totals,perturbed=trials,result_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),plant_sha256=hashlib.sha256(bytes(synthetic)).hexdigest())
    (HERE/'audit.json').write_text(json.dumps(output,indent=2))
    print(output)
if __name__=='__main__':audit()

