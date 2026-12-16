from controls import *
def main():
    from pathlib import Path
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    src=ROOT/'experiments/three_slot_chart_transfer'
    chart=json.loads((src/'all_panels.json').read_bytes())['recipe']
    cfg={k:json.loads((src/f'packing{k}.json').read_bytes()) for k in [4,5,6]}
    rng=random.Random(1005);us=list(itertools.chain.from_iterable(cfg[5]));deck=rng.sample(range(83),83)
    plant={p:trace(chart,rng.choices(us,k=24),deck) for p in rows}
    cases=[];lines=[]
    for tag,rs,n in [('plant',plant,18)]+[(str(n),rows,n) for n in [12,18,24,28]]:
        labels=sorted({c for row in rs.values() for c in row[:n]})
        for j in range(18):
            k=[4,5,6][j%3];gs=cfg[k]
            if sum(2*len(g)+1 for g in gs)<len(labels):continue
            fields=[len(rs),len(gs),len(labels),len(cases)+1,100000];op=0
            for p,row in rs.items():
                fields.extend([n,0])
                for c in row[:n]:
                    fields.extend([labels.index(c),op]);op+=1
            for g in gs:
                rename={s:q for q,s in enumerate([s for u in g for s in (2*u+1,2*u+2)],1)}
                fields.extend([len(g),*(rename.get(chart[u],0) for u in g)])
            lines.append(' '.join(map(str,fields)));cases.append((tag,rs,n,gs))
    (HERE/'prefix.in').write_text('\n'.join(lines)+'\n')
    cmd=['docker','run','--rm','--cpus=12','--entrypoint','sh','-v',str(HERE)+':/case','eyes-kissat-proof-n859','-c',
         'cd /tmp && split -n r/24 /case/prefix.in job && ls job* | xargs -P12 -I@ sh -c "/case/prefix < @ > out@" && cat outjob*']
    res=subprocess.run(cmd,text=True,capture_output=True,check=True)
    scores={};fits={}
    for line in res.stdout.splitlines():
        j,e,*v=map(int,line.split());tag,rs,n,gs=cases[j-1];scores.setdefault(tag,[]).append(e)
        if e or tag in fits:continue
        it=iter(v);label={};words={}
        for p,row in rs.items():
            w=[gs[next(it)][next(it)] for _ in range(n)];words[p]=w
            cards=trace(chart,w,list(range(83)))
            for slot,c in zip(cards,row):assert label.setdefault(slot,c)==c
        assert len(set(label.values()))==len(label)
        label.update(zip(sorted(set(range(83))-label.keys()),sorted(set(range(83))-set(label.values())),strict=True))
        d=[label[i] for i in range(83)]
        assert all(trace(chart,words[p],d)==row[:n] for p,row in rs.items())
        fits[tag]=dict(chart=chart,deck=d,words=words)
    (HERE/'prefix.json').write_text(json.dumps(dict(scores=scores,fits=fits,plant=plant),indent=2))
    print({tag:min(v) for tag,v in scores.items()})
if __name__=='__main__':main()
