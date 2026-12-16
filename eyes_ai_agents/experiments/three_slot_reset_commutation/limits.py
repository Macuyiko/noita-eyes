from run import *
import subprocess
def batch(lines):
    (HERE/'limits.in').write_text('\n'.join(lines)+'\n')
    cmd=['docker','run','--rm','--cpus=12','--entrypoint','sh','-v',str(HERE)+':/case','eyes-kissat-proof-n859','-c',
         'cd /tmp && split -n r/24 /case/limits.in job && ls job* | xargs -P12 -I@ sh -c "/case/domains < @ > out@" && cat outjob*']
    out=subprocess.run(cmd,text=True,capture_output=True,check=True)
    return [list(map(int,l.split())) for l in out.stdout.splitlines()]
def main():
    src=(HERE/'jobs.in').read_text().splitlines()
    result=json.loads((HERE/'affine.json').read_bytes())
    names=[p for p in result if p!='plant']
    current={p:result[p]['maximum'] for p in names}
    pool=list(range(6806*8));rounds=[]
    while pool:
        lines=[]
        for j in pool:
            parts=src[j].split();m=current[names[j//6806]]+1;parts[2]=str(m)
            lines.append(' '.join(parts[:127+m]))
        replies=batch(lines);assert len(replies)==len(pool)
        sat=[i for i,ok,_,_ in replies if ok];un=[i for i,_,stop,_ in replies if stop]
        rounds.append(dict(tested=len(pool),sat=sat,unresolved=un,nodes=sum(r[3] for r in replies)))
        print(len(pool),len(sat),len(un),flush=True)
        if un:break
        for p in {names[j//6806] for j in sat}:current[p]+=1
        pool=sat
    (HERE/'limits.json').write_text(json.dumps(dict(maximum=current,rounds=rounds),indent=2))
if __name__=='__main__':main()
