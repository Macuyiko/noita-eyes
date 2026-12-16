from run import *
import subprocess
def main():
    lim=json.loads((HERE/'limits.json').read_bytes())
    stat=json.loads((HERE/'affine.json').read_bytes())
    src=(HERE/'jobs.in').read_text().splitlines()
    extra=[j for r in lim['rounds'] for j in r['sat']]
    rows=json.loads(CORPUS.read_bytes())['full'];key=json.loads(KEY.read_bytes());z=key['recipe']
    mandatory=bound(key['panels']['E2']['word'],rows['E2'],z)
    jobs=[];want={}
    for idx,(p,n) in enumerate(lim['maximum'].items()):
        a,b=stat[p]['best_settings'][0];j=idx*6806+83*(a-1)+b
        if n>stat[p]['maximum']:j=next(k for k in extra if k//6806==idx)
        parts=src[j].split();parts[2]=str(n)
        jobs.append(' '.join(parts[:127+n]));want[j]=(p,n)
    cmd=['docker','run','--rm','-i','--entrypoint','/case/recover','-v',str(HERE)+':/case','eyes-kissat-proof-n859']
    out=subprocess.run(cmd,input='\n'.join(jobs)+'\n',text=True,capture_output=True,check=True)
    fits={}
    for line in out.stdout.splitlines():
        j,ok,stop,nodes,*word=map(int,line.split());name,n=want[j];assert ok and not stop and len(word)==n
        q=j%6806;a,b=q//83+1,q%83;normal=[(a*v+b)%83 for v in rows[name][:n]]
        merged=mandatory|bound(word,normal,z)
        assert len(set(merged.values()))==len(merged) and all(merged[c]==s for c,s in mandatory.items())
        deck=[None]*83
        for c,s in merged.items():deck[s]=c
        left=iter(sorted(set(range(83))-merged.keys()))
        deck=[next(left) if v is None else v for v in deck]
        d=[((v-b)*pow(a,-1,83))%83 for v in deck]
        for c,u in zip(rows[name],word):
            h=d.index(c);assert h==2*u+1
            t=h+1;s=z[u];d[h],d[t],d[s]=d[s],d[h],d[t]
        fits[name]=dict(a=a,b=b,canonical_entry=deck,word=word)
    assert set(fits)==set(lim['maximum'])
    (HERE/'max_witnesses.json').write_text(json.dumps(fits,indent=2))
if __name__=='__main__':main()
