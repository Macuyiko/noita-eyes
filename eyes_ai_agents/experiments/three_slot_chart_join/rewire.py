from joins import HERE,PREV,body,json,subprocess
def scan(x,row,tag):
    a,b=row['raw']
    fields=[b,a,3,*x[:b],*row['word'],*row['recipe']]
    cmd=['docker','run','--rm','-i','--entrypoint','/case/rewire','-v',str(HERE)+':/case','eyes-kissat-proof-n859']
    out=subprocess.run(cmd,input=' '.join(map(str,fields)),text=True,capture_output=True,check=True)
    meta,z,w=[list(map(int,line.split())) for line in out.stdout.splitlines()]
    start,tests,fits,extensions=meta
    ct=x[start:b];cards=body.physical(z,w,list(range(83)))
    m=dict(zip(cards,ct));assert len(set(ct))==len(m)==len(set(zip(cards,ct)))
    m.update(zip(sorted(set(range(83))-m.keys()),sorted(set(range(83))-set(ct)),strict=True))
    d=[m[i] for i in range(83)]
    assert body.physical(z,w,d)==ct
    assert w[a-start:]==row['word']
    result=dict(raw=[start,b],recipe=z,word=w,deck=d,scanned=tests,fit=fits,extendable=extensions)
    (HERE/(tag+'.json')).write_text(json.dumps(result,indent=2));print(tag,meta,flush=True)
if __name__=='__main__':
    x=json.loads((HERE.parents[1]/'data/corpus.json').read_bytes())['full']['E2']
    for name in ['rev_22','warm_22','pool_26_118']:
        scan(x,json.loads((PREV/(name+'.json')).read_bytes()),'rewire_'+name)
