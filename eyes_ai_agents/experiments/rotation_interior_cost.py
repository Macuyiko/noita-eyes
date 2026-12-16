from rotation_cost_audit import *
def main():
    data=json.loads(CORPUS.read_bytes())['full']
    w,o=setup(data)
    opt={k:v for k,v in o.items() if min(j for name,j in w if name==k[0])<k[1]<max(j for name,j in w if name==k[0])}
    result=analyze(data,w,opt,time.monotonic()+80)
    bounds=verify(data,w,opt,result['cores'])
    print(bounds,flush=True)
    p=Path(__file__)
    p.with_suffix('.json').write_text(json.dumps(dict(bounds=bounds,cores=result['cores'],coordinates='raw zero-based header-inclusive, named window offsets',hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in (p,CORPUS,p.with_name('paperclip_three_distances.py'),p.with_name('rotation_lower.py'),p.with_name('rotation_cost_audit.py'))}),indent=1))
if __name__=='__main__':main()
