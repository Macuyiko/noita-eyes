from joins import HERE,PREV,body,json,subprocess
def main():
    x=json.loads((HERE.parents[1]/'data/corpus.json').read_bytes())['full']['E2']
    root=json.loads((HERE/'full_body.json').read_bytes())
    roots=[r for r in json.loads((HERE/'beam_1.json').read_bytes()) if r['raw'][0]==3]
    parents=[roots[i%len(roots)] for i in range(24)]
    for gen in range(6):
        for j,r in enumerate(parents):
            a,b=r['raw']
            fields=[b,a,0,*x[:b],*r['word'],*r['recipe'],10000+100*gen+j]
            (HERE/('beam%02d'%j)).write_text(' '.join(map(str,fields)))
        cmd=['docker','run','--rm','--cpus=12','--entrypoint','sh','-v',str(HERE)+':/case','eyes-kissat-proof-n859','-c',
             'cd /case && ls beam[0-9][0-9] | xargs -P12 -I@ sh -c "/case/diverse < @ > ans@"']
        subprocess.run(cmd,check=True)
        nextgen=[]
        for j,parent in enumerate(parents):
            meta,z,w=[list(map(int,line.split())) for line in (HERE/('ansbeam%02d'%j)).read_text().splitlines()]
            a,tests,fits,extendable=meta;b=len(x);ct=x[a:]
            cards=body.physical(z,w,list(range(83)));m=dict(zip(cards,ct))
            assert len(m)==len(set(ct))==len(set(zip(cards,ct)))
            m.update(zip(sorted(set(range(83))-m.keys()),sorted(set(range(83))-set(ct)),strict=True));deck=[m[i] for i in range(83)]
            assert body.physical(z,w,deck)==ct and w[parent['raw'][0]-a:]==parent['word']
            nextgen.append(dict(raw=[a,b],recipe=z,word=w,deck=deck,scanned=tests,fit=fits,extension=extendable))
        nextgen.sort(key=lambda r:r['raw'][0])
        best=nextgen[0]
        (HERE/('alternate_header_%d.json'%gen)).write_text(json.dumps(nextgen,indent=2))
        print(gen,[r['raw'][0] for r in nextgen],flush=True)
        if best['raw'][0]==0:
            (HERE/'full_panel.json').write_text(json.dumps(best,indent=2))
            break
        parents=[nextgen[j%12] for j in range(24)]
if __name__=='__main__':main()


