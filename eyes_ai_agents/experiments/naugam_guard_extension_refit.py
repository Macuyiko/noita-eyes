"""Refit all initial positions at increasing common continuation horizons."""
from naugam_joint_opening_guard import here, source, rows, tape, np, njit, json, ThreadPoolExecutor, Path, sha256
from naugam_guard_extension import extend

@njit
def grade(deck,ws):
    ts=[]
    bad=0
    dist=0
    for word in ws:
        hs=tape(deck,word);ts.append(hs)
        for t,h in enumerate(hs):
            p=(33*h+8*t)%83
            if p>40:
                bad+=1
                dist+=min(83-p,p-40,6)
    e=np.count_nonzero(ts[0][:49]!=ts[1][:49])+np.count_nonzero(ts[2][:42]!=ts[3][:42])
    return 6*(e-14)+2*bad+.25*dist

@njit(nogil=True)
def fit(start,ws,seed):
    np.random.seed(seed)
    best=start.copy()
    low=grade(best,ws)
    for k in range(120000):
        if low==0:break
        if k%12000==0:
            d=best.copy()
            score=low
        i,j=np.random.randint(83),np.random.randint(83)
        d[i],d[j]=d[j],d[i]
        val=grade(d,ws)
        if val<low:
            low=val
            best=d.copy()
        temp=.16+1.6*(1-k%12000/12000)**2
        if val<=score or np.random.rand()<np.exp((score-val)/temp):score=val
        else:d[i],d[j]=d[j],d[i]
    return best,low

if __name__=="__main__":
    prior=here/"naugam_joint_opening_guard.json"
    initial=json.loads(prior.read_bytes())["results"]["eyes"]["physical_deck"]
    start=np.array([initial[33*i%83] for i in range(83)])
    out={}
    for extra in [1,4,5,6,7,8,12,16,24,32,48]:
        ws=tuple(np.array(rows[n][1:e+extra]) for n,e in [('E1',50),('W1',50),('E4',43),('E5',43)])
        fit(start,ws,2005)
        with ThreadPoolExecutor(12) as pool:
            fits=list(pool.map(lambda seed:fit(start,ws,seed),range(2005,2029)))
        d,low=min(fits,key=lambda v:v[1])
        phys=[int(d[i*pow(33,-1,83)%83]) for i in range(83)]
        checked=extend(phys,set(phys),ws,83,33,8,41)["possible"]
        if low==0:
            assert checked
            heads=[]
            for w in ws:
                cards=phys.copy();hs=[]
                for c in w:
                    i=cards.index(c);hs.append(i);j=(i+33)%83
                    cards[i],cards[j]=cards[j],cards[i];cards=cards[-8:]+cards[:-8]
                heads.append(hs)
            edits=[sum(i!=j for i,j in zip(heads[k][:lim],heads[k+1][:lim])) for k,lim in [(0,49),(2,42)]]
            assert edits==[6,8]
        out[extra]=dict(score=low,perfect=sum(s==0 for _,s in fits),physical_deck=phys)
        print(extra,low,out[extra]["perfect"],flush=True)
        if low:break
        start=d
    files=[source,prior,Path(__file__),here/"naugam_guard_extension.py",here/"naugam_common_circle_witness.py"]
    Path(__file__).with_suffix(".json").write_text(json.dumps(dict(result=out,coordinates="Common raw1 reset, four opening-fit stops 50/50/43/43 exclusive. Same edit budgets only on original openings. Increasing horizons fitted retrospectively. 24 restarts x 120000 swaps per horizon.",hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=2))

