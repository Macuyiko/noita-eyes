from fresh_slots import *
T=Path(__file__)
def main():
    data=json.loads(C.read_bytes())['full']
    jobs=[]
    for h in (0,1):
        fresh=[e for e in policies(data)[1] if all(data[a].index(data[a][i],h)==i for a,i in e[:2])]
        for k,sub in [(37,[3,5,7]),(37,[3,5,6]),(37,[3,5,8]),(43,list(range(9))),(44,list(range(9)))]:
            jobs.append((h,k,[fresh[j] for j in sub]))
    def run(job):
        h,k,sub=job
        v=check(groups(data,h,sub),k,60000000)
        print(h,k,[e[1][1] for e in sub],v,flush=True)
        return dict(h=h,k=k,edges=sub,answer=v)
    with ThreadPoolExecutor(10) as pool:out=list(pool.map(run,jobs))
    T.with_suffix('.json').write_text(json.dumps(out))
if __name__=='__main__':main()
