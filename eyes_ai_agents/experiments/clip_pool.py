from clip_table import *
B=Path(__file__)
def feasible(rank,table,forced):
 for (k,t),b in forced.items():
    if (k,t-1) in forced:continue
    x,y=data[k][t-1:t+1]
    if x not in rank:continue
    d=(rank[y]-rank[x])%83
    if 3<=d<=80 and all(h in table and table[h]!=b for h in range(d-1,d+2)):return False
 return True
if __name__=='__main__':
    args=problem(data,es)
    t=time.monotonic();keep=[];report=[]
    with ThreadPoolExecutor(12) as pool:
        for i,(xs,hist) in enumerate(pool.map(lambda i:run(args,2137000+i,50,50000,50),range(1200))):
            a=0
            for x in xs:
                dec=unpack(args,x)
                if feasible(*dec):
                    a+=1
                    if make(data,*dec,True):keep.append(x)
            report.append((len(xs),a,len(keep)))
            if i%100==99:
                print(i,len(keep),np.sum(report,axis=0)[:2],round(time.monotonic()-t,1),flush=True)
                np.save(B.with_suffix('.npy'),np.array(keep))
                B.with_suffix('.json').write_text(json.dumps(report))
