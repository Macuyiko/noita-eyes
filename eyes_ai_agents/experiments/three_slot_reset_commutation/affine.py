from run import *
import subprocess
def scan():
    key=json.loads(KEY.read_bytes());rows=json.loads(CORPUS.read_bytes())['full']
    z=key['recipe'];known=bound(key['panels']['E2']['word'],rows['E2'],z)
    deck=[-1]*83
    for c,slot in known.items():deck[slot]=c
    fixed=' '.join(map(str,z+deck));names=[p for p in rows if p!='E2']
    meta=[];lines=[]
    def add(name,a,b,ct,cap=100000):
        meta.append((name,a,b))
        lines.append(f'{len(meta)-1} {cap} {len(ct)} {fixed} '+' '.join(map(str,ct)))
    for p in names:
        for a in range(1,83):
            for b in range(83):
                add(p,a,b,[(a*c+b)%83 for c in rows[p][:32]])
    # A transformed E2 positive verifies all affine conventions and the same partial-deck entry.
    for a,b in [(1,0),(1,41),(7,24),(82,5)]:
        physical=[(a*c+b)%83 for c in rows['E2']]
        add('plant',a,b,[((v-b)*pow(a,-1,83))%83 for v in physical])
    def batch(req):
        (HERE/'jobs.in').write_text('\n'.join(req)+'\n')
        cmd=['docker','run','--rm','--cpus=12','--entrypoint','sh','-v',str(HERE)+':/case','eyes-kissat-proof-n859','-c',
             'cd /tmp && split -n r/24 /case/jobs.in job && ls job* | xargs -P12 -I@ sh -c "/case/affine < @ > out@" && cat outjob*']
        out=subprocess.run(cmd,text=True,capture_output=True,check=True)
        return [list(map(int,l.split())) for l in out.stdout.splitlines()]
    answers=batch(lines)
    assert len(answers)==len(meta) and len({r[0] for r in answers})==len(meta)
    capped=[r[0] for r in answers if r[3]]; (HERE/'hard.in').write_text('\n'.join(lines[j] for j in capped)+'\n')
    result={}
    for p in names+['plant']:
        subset=[(meta[j][1:],best,calls,stopped,win) for j,best,calls,stopped,win in answers if meta[j][0]==p]
        result[p]=dict(maximum=max(t[1] for t in subset),capped=sum(t[3] for t in subset),pass_count=sum(t[4] for t in subset),settings=len(subset),
                       translation_max=max((t[1] for t in subset if t[0][0]==1),default=0),
                       best_settings=[t[0] for t in subset if t[1]==max(q[1] for q in subset)][:10]) if p=='plant' else summarize(subset)
    assert result['plant']['pass_count']==4
    (HERE/'affine.json').write_text(json.dumps(result,indent=2))
    print([(p,r['maximum'],r['capped'],r['pass_count']) for p,r in result.items()])
def summarize(subset):
    m=max(t[1] for t in subset)
    return dict(maximum=m,capped=sum(t[3] for t in subset),pass_count=sum(t[4] for t in subset),settings=len(subset),
                translation_max=max(t[1] for t in subset if t[0][0]==1),nodes=sum(t[2] for t in subset),
                best_settings=[t[0] for t in subset if t[1]==m][:10],
                histogram=dict(sorted(Counter(t[1] for t in subset).items())))
if __name__=='__main__':scan()

