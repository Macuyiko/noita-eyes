from fresh_slots import *
T=Path(__file__)
def main():
    data=json.loads(C.read_bytes())['full']
    out=[]
    for h in (1,0):
        es=policies(data)[0]
        gs=groups(data,h,es)[:12]
        for k in (50,51,52,53,54):
            v=census(83,gs,k)
            print(h,k,v['unknown'],v['fits'],v['empty'],flush=True)
            out.append(dict(h=h,k=k,result=v))
            if v['unknown'] or v['fits']:break
    T.with_suffix('.json').write_text(json.dumps(out))
if __name__=='__main__':main()
