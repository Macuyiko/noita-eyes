import itertools,json,random
from pathlib import Path
from hashlib import sha256
from pair_header_prefix_geometry import cases,deck,geometry,INDEX,EDGES


def sample_embedding(l,r,first,second,rng):
    g,h1,h2=geometry(first,second)
    f=dict(zip(l[1:],r[1:]))
    assignment={l[0]:h1,r[0]:h2}
    pending=set(f)|set(f.values())
    starts=list(set(f)-set(f.values()))
    paths=[]
    while pending:
        label=starts.pop() if starts else min(pending)
        path=[]
        while label in pending:
            path.append(label)
            pending.remove(label)
            if label not in f:break
            label=f[label]
        paths.append((path,path[-1] in f))
    rng.shuffle(paths)
    paths.sort(key=lambda z:(not bool(set(z[0])&assignment.keys()),-len(z[0])))
    for path,closed in paths:
        vals=list(range(83));rng.shuffle(vals)
        occupied=set(assignment.values())
        for v in vals:
            steps=[]
            for label in path:
                if v in steps or (assignment[label]!=v if label in assignment else v in occupied):break
                steps.append(v);v=g[v]
            else:
                if closed and v!=steps[0]:continue
                assignment.update(zip(path,steps))
                break
        else:return None
    return assignment


def replay(l,r,first,second,chart,order):
    # order is a common total order on slots. Every ordinary input has one
    # orientation, including when a previously seen position pair is reused.
    ds=[list(range(13)),list(range(13))]
    commands=[[],[]]
    for i,labels in enumerate(zip(l,r)):
        for j,label in enumerate(labels):
            d=ds[j];v=chart[label]
            if v>=78:cmd=('aux',v)
            else:
                slots=[d.index(card) for card in EDGES[v]]
                if 0 in slots:return None
                a,b=sorted(slots,key=order.index)
                cmd=('pair',a,b)
                d[0],d[a],d[b]=d[a],d[b],d[0]
            commands[j].append(cmd)
        if i and commands[0][-1]!=commands[1][-1]:return None
    return commands


def main():
    src=Path('data/corpus.json')
    bounds=Path(__file__).with_name('pair_header_prefix_geometry.json')
    p=json.loads(src.read_bytes())['full']
    rr=json.loads(bounds.read_bytes())['results']
    rng=random.Random(20340);out={}
    for pair,data in rr.items():
        a,b=pair.split('/')
        n=max(data['maxima'].values())
        l,r=p[a][:n+1],p[b][:n+1]
        opts=[c for c in cases() if data['maxima'][c[0]]==n]
        for trial in range(1500):
            name,first,second=rng.choice(opts)
            order=rng.sample(range(1,13),12)
            if any(order.index(x)>order.index(y) for x,y in (c for c in [first,second] if c)):continue
            chart=sample_embedding(l,r,first,second,rng)
            if not chart:continue
            cmds=replay(l,r,first,second,chart,order)
            if cmds:
                assert len(chart)==len(set(chart.values()))
                # Supply the entire bijection, including unused symbols.
                unused=iter(sorted(set(range(83))-set(chart.values())))
                full=[chart[i] if i in chart else next(unused) for i in range(83)]
                assert replay(l,r,first,second,full,order)==cmds
                out[pair]=dict(length=n,chart=full,order=order,commands=cmds,geometry=name,trial=trial)
                break
    # Independent forward encryption of the fitted common input; direct
    # repetition-pattern contradiction at the very next cell sets an
    # upper bound for any fixed-position-shuffle model.
    for pair,witness in out.items():
        a,b=pair.split('/')
        n=witness['length']
        rows=[p[a],p[b]]
        next_prefix=[seq[1:n+2] for seq in rows]
        edges=set(zip(*next_prefix))
        assert any(len(set(seq))!=len(edges) for seq in next_prefix)
        for expected,commands in zip(rows,witness['commands']):
            d=list(range(13))
            encoded=[]
            for cmd in commands:
                if cmd[0]=='aux':
                    idx=cmd[1]
                else:
                    _,i,j=cmd
                    idx=INDEX[tuple(sorted((d[i],d[j])))]
                    d[0],d[i],d[j]=d[i],d[j],d[0]
                encoded.append(witness['chart'].index(idx))
            assert encoded==expected[:n+1]
        assert witness['commands'][0][1:]==witness['commands'][1][1:]
    print(len(out),'missing',sorted(set(rr)-set(out)))
    report=dict(results=out,budget_per_pair=1500,seed=20340,scope='Raw0 common reset, 13-card sorted-orientation pair reads and five static auxiliaries, raw1 onward common inputs. Separate keys fitted for pairs. All exposed.',
                hashes={str(f):sha256(f.read_bytes()).hexdigest() for f in (src,bounds,Path(__file__),Path(__file__).with_name('pair_header_prefix_geometry.py'))})
    Path(__file__).with_suffix('.json').write_text(json.dumps(report,indent=1))


if __name__=='__main__':
    main()
