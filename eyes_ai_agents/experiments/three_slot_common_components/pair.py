from controls import *
def main():
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    src=ROOT/'experiments/three_slot_chart_transfer'
    chart=json.loads((src/'all_panels.json').read_bytes())['recipe']
    cfg={k:json.loads((src/f'packing{k}.json').read_bytes()) for k in (5,6)}
    rng=random.Random(10051);deck=rng.sample(range(83),83)
    plant={p:trace(chart,rng.choices(list(itertools.chain.from_iterable(cfg[6])),k=len(rows[p])),deck) for p in ['E1','W1']}
    cases=[];lines=[]
    for tag,names,rs in [('plant',['E1','W1'],plant),('first',['E1','W1'],rows),('west',['W1','W2'],rows)]:
        labels=sorted(set(itertools.chain.from_iterable(rs[p] for p in names)))
        for j in range(24):
            gs=cfg[5+j%2]
            if sum(2*len(g)+1 for g in gs)<len(labels):continue
            fields=[len(names),len(gs),len(labels),len(cases)+1,500000];op=0
            for p in names:
                fields.extend([len(rs[p]),0])
                for c in rs[p]:fields.extend([labels.index(c),op]);op+=1
            for g in gs:
                rename={s:q for q,s in enumerate([s for u in g for s in (2*u+1,2*u+2)],1)}
                fields.extend([len(g),*(rename.get(chart[u],0) for u in g)])
            lines.append(' '.join(map(str,fields)));cases.append((tag,rs,names,gs))
    (HERE/'pair.in').write_text('\n'.join(lines)+'\n')
    cmd=['docker','run','--rm','--cpus=12','--entrypoint','sh','-v',str(HERE)+':/case','eyes-kissat-proof-n859','-c',
         'cd /tmp && split -n r/24 /case/pair.in job && ls job* | xargs -P12 -I@ sh -c "/case/pair < @ > out@" && cat outjob*']
    res=subprocess.run(cmd,text=True,capture_output=True,check=True)
    scores={};fits={}
    for line in res.stdout.splitlines():
        j,horizon,e,*v=map(int,line.split());tag,rs,names,gs=cases[j-1];scores.setdefault(tag,[]).append([horizon,e])
        if e or horizon<140 or tag in fits:continue
        it=iter(v);label={};words={}
        for p in names:
            w=[gs[next(it)][next(it)] for _ in rs[p]];words[p]=w
            cards=trace(chart,w,list(range(83)))
            for slot,c in zip(cards,rs[p]):assert label.setdefault(slot,c)==c
        assert len(set(label.values()))==len(label)
        label.update(zip(sorted(set(range(83))-label.keys()),sorted(set(range(83))-set(label.values())),strict=True))
        d=[label[i] for i in range(83)]
        assert all(trace(chart,words[p],d)==rs[p] for p in names)
        fits[tag]=dict(chart=chart,deck=d,words=words)
    (HERE/'pair.json').write_text(json.dumps(dict(scores=scores,fits=fits,plant=plant),indent=2))
    print({tag:max((h,-e) for h,e in v) for tag,v in scores.items()})
if __name__=='__main__':main()
