from joins import HERE,PREV,unpack,body,json,subprocess,itertools

def solve(k,word,trace,want):
    cmd=['docker','run','--rm','-i','--entrypoint','/case/project','-v',str(HERE)+':/case','eyes-kissat-proof-n859']
    data=' '.join(map(str,[k,len(word),want,*[v for p in zip(word,trace) for v in p]]))
    out=subprocess.run(cmd,input=data,text=True,capture_output=True,check=True)
    count,fit,head,tail,external,*chart=map(int,out.stdout.split())
    assert head+tail+external==fit
    return dict(count=count,fit=fit,head=head,tail=tail,external=external,chart=chart)
def main():
    x=json.loads((HERE.parents[1]/'data/corpus.json').read_bytes())['full']['E2']
    records={}
    for name in ['rev_22','warm_22']:
        seed=json.loads((PREV/(name+'.json')).read_bytes())
        chart,_,w,l=next(g for g in unpack(x,seed) if 29 in g[3])
        pos=sorted(w);result=solve(len(chart),[w[i] for i in pos],[x[i] for i in pos],29)
        print(name,len(chart),result,flush=True);records[name]=dict(positions=pos,word=[w[i] for i in pos],**result)
    (HERE/'projection.json').write_text(json.dumps(records,indent=2))
if __name__=='__main__':main()
