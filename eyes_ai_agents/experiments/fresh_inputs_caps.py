from fresh_slots import *
T=Path(__file__)
def main():
    data=json.loads(C.read_bytes())['full']
    jobs=[]
    for h in (0,1):
        edges=policies(data)[1]
        anchors=[e for e in edges if all(data[a].index(data[a][i],h)==i for a,i in e[:2])]
        few=[anchors[i] for i in [3,5,7,6,8]]
        for k in (37,41,42,43):
            jobs.append((h,k,anchors))
        for sub in [few]+[few[:j]+few[j+1:] for j in range(len(few))]:
            jobs.append((h,37,sub))
    def run(job):
        h,k,sub=job
        v=check(groups(data,h,sub),k,12000000)
        print(h,k,len(sub),v,flush=True)
        return dict(h=h,k=k,edges=sub,answer=v)
    with ThreadPoolExecutor(12) as pool:out=list(pool.map(run,jobs))
    T.with_suffix('.json').write_text(json.dumps(out))
if __name__=='__main__':main()
