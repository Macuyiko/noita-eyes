import json,subprocess
from completions import HERE,ROOT,CORPUS,KEY

def decode(chart,deck,ct):
    state=list(deck);w=[]
    for c in ct:
        h=state.index(c)
        if h%2==0:break
        u=(h-1)//2;t=h+1;z=chart[u]
        w.append(u);state[h],state[t],state[z]=state[z],state[h],state[t]
    return w

def main():
    rows=json.loads(CORPUS.read_bytes())['full']
    seed=json.loads(KEY.read_bytes());w=seed['word'];ct=rows['E2']
    assert all(len(set(r[:7]))==7 and set(r[1:7])<=set(ct) for r in rows.values())
    assert len({r[0] for r in rows.values()})==9
    pop=[seed['recipe']]
    for gen in range(12):
        for i,z in enumerate(pop):
            fields=[len(w),100100+gen*20+i,*[c for r in rows.values() for c in r[:7]],*ct,*w,*z]
            (HERE/('case%02d'%i)).write_text(' '.join(map(str,fields)))
        cmd=['docker','run','--rm','--cpus=12','--entrypoint','sh','-v',str(HERE)+':/case','eyes-kissat-proof-n859','-c',
             'cd /case && seq -w 0 '+str(len(pop)-1)+' | xargs -P12 -I@ sh -c \'j=$(printf "%02d" $(expr @ + 0)); /case/scan < case$j > result$j\'']
        subprocess.run(cmd,check=True)
        found=[]
        for i in range(len(pop)):
            counts,score,z,d=[list(map(int,line.split())) for line in (HERE/('result%02d'%i)).read_text().splitlines()]
            assert sorted(d)==list(range(83)) and decode(z,d,ct)==w
            lengths={p:len(decode(z,d,r)) for p,r in rows.items()}
            assert sorted(min(v,7) for v in lengths.values())==score
            found.append(dict(counts=counts,score=score,recipe=z,deck=d,lengths=lengths))
        found.sort(key=lambda r:r['score'],reverse=True)
        (HERE/('generation%d.json'%gen)).write_text(json.dumps(found,indent=2))
        print(gen,found[0]['score'],found[0]['counts'],flush=True)
        if min(found[0]['score'])==7:break
        distinct=list(dict.fromkeys(tuple(f['recipe']) for f in found))[:4]
        pop=[distinct[i%len(distinct)] for i in range(12)]
if __name__=='__main__':main()
