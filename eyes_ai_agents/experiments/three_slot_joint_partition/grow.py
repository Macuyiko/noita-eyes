from experiment import *
def main():
    tasks=[];info={}
    for tag,rels in [('H2',[REL[0]]),('both',REL)]:
        names=list(dict.fromkeys(n for r in rels for n in [r[0],r[2]]))
        bounds={n:(0,len(ROWS[n])) for n in names}
        for j in range(36):
            gs=json.loads((SOURCE/('packing%d.json'%[4,5,6][j%3])).read_bytes())
            seed=100500+len(tasks);arr=list(map(int,make(ROWS,bounds,rels,gs,seed,800000).split()))
            i=5
            for p in names:
                windows=[(s,s+r[4]) for r in rels for n,s in [(r[0],r[1]),(r[2],r[3])] if n==p]
                n=arr[i];i+=2;arr[i:i]=[min(a for a,b in windows),max(b for a,b in windows)];i+=2+2*n
            tasks.append(' '.join(map(str,arr)));info[seed]=(tag,bounds,rels,gs)
    (HERE/'growth.in').write_text('\n'.join(tasks)+'\n')
    cmd=['docker','run','--rm','--cpus=12','--entrypoint','sh','-v',str(HERE)+':/case','eyes-kissat-proof-n859','-c',
         'cd /tmp && split -n r/24 /case/growth.in job && ls job* | xargs -P12 -I@ sh -c "/case/grow < @ > out@" && cat outjob*']
    out=subprocess.run(cmd,text=True,capture_output=True,check=True)
    fits={};scores={}
    for line in out.stdout.splitlines():
        seed,margin,e,*pairs=map(int,line.split());tag,bounds,rels,gs=info[seed]
        scores.setdefault(tag,[]).append([margin,e])
        if margin>=128 and not e and tag not in fits:fits[tag]=witness(ROWS,bounds,rels,gs,pairs)
    assert sum(map(len,scores.values()))==len(tasks)
    (HERE/'growth.json').write_text(json.dumps(dict(scores=scores,fits=fits),indent=2))
    print({t:max((m,-e) for m,e in rs) for t,rs in scores.items()})
if __name__=='__main__':main()
