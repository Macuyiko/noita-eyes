from lag_spacing_stress import *
def reference(y,row,a,b,cap):
    test=y.copy()
    for pos in row[2:2+row[1]]:
        slot=slice(pos+a,pos+b+1)
        test[slot]=y[slot][::-1]
    for i in range(len(data)):
        u,v=start[i:i+2]
        for g in range(1,cap+1):
            if (test[u:v-g]==test[u+g:v]).sum()!=(y[u:v-g]==y[u+g:v]).sum():return y
    return test
def main():
    owner=np.repeat(np.arange(9),np.diff(start))
    rec=[]
    for strict,cap in [(False,8),(True,8),(True,12),(True,20)]:
        opt,tickets,_=prepare(strict)
        accepted=0;y=x.copy()
        for seed in range(500):
            rng=np.random.RandomState(seed)
            row=opt[tickets[rng.randint(len(tickets))]]
            a=rng.randint(row[0]);b=rng.randint(row[0]-1)
            if b>=a:b+=1
            if b<a:a,b=b,a
            expected=reference(y,row,a,b,cap)
            result=chain(y,opt,tickets,1,seed,owner,cap)
            assert np.array_equal(result,expected)
            assert np.array_equal(reference(result,row,a,b,cap),y)
            accepted+=int(not np.array_equal(result,y));y=result
        rec.append([strict,cap,accepted])
    runs={}
    for k,r in data.items():
        runs[k]=[(i,g,h,r[i],r[i+h]) for g in range(2,13) for h in range(1,12) for i in range(len(r)-g-h) if r[i]==r[i+g] and r[i+h]==r[i+h+g]]
    assert [k for k in data if runs[k]]==['E3']
    print(rec,runs)
    files=[Path(__file__),src]+[P.with_name('lag_spacing_'+a+'.'+b) for a in ('full','stress') for b in ('json','py')]
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(checks=rec,seed_range=[0,500],coordinates='raw zero-based header-inclusive. (start,lag,spacing,first symbol,second symbol)',exceptions=runs,hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in files}),indent=1))
if __name__=='__main__':main()
