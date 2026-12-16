"""Cross-panel pivot opening test with fixed static outputs and shared input groups."""
from itertools import combinations
from pathlib import Path
from hashlib import sha256
import json
import z3
from pair_header_nine_openings import new,bv,power2,plant


def forward_verify(rows,chart,n,group):
    streams=[]
    for row in rows:
        d=[1<<i for i in range(13)]; seq=[]
        encoded=[]
        for label in row[:n+1]:
            v=chart[label]
            if v>=8192:
                cmd=[-1,v]; output=v
            else:
                i,j=[k for k in range(13) if v&d[k]]
                assert i>0
                cmd=[i,j];output=d[i]|d[j]
                d[0],d[i],d[j]=d[i],d[j],d[0]
            seq.append(cmd);encoded.append(chart.index(output))
        assert encoded==row[:n+1]
        streams.append(seq)
    assert all(v[1:n]==streams[0][1:n] for v in streams)
    assert len({tuple(streams[g][n]) for g in group})<=1
    return streams


def solve(rows,aux,n,group):
    s=z3.SolverFor('QF_BV');s.set(timeout=30000)
    labels=sorted(set(x for row in rows for x in row[:n+1]))
    chart={x:new(f'c{x}') for x in labels}
    for c,v in chart.items():
        if c in aux:s.add(v==1<<(13+sorted(aux).index(c)))
        else:s.add(v&8191==v,power2(v&(v-1)))
    s.add(z3.Distinct(list(chart.values())))
    # Sorted nonpivot slot pair, or an auxiliary selecting no slot.
    ghost=[bv(1<<j) for j in range(13)]; shared=[]
    for i in range(n):
        low,hi,aux_read=new(f'l{i}'),new(f'r{i}'),new(f'u{i}')
        def selected(sel):
            v=bv(0)
            for k in range(1,13):
                v=v|z3.If(sel==1<<k,ghost[k],bv(0))
            return v
        left,right=selected(low),selected(hi)
        s.add(z3.Or(z3.And(low==0,hi==0,aux_read&8191==0,power2(aux_read)),
                    z3.And(low&8190==low,hi&8190==hi,power2(low),power2(hi),z3.ULT(low,hi),aux_read==0)))
        shared.append(left|right|aux_read)
        if i+1<n:
            ghost=[z3.If(low==0,ghost[0],left)]+[z3.If(low==1<<k,right,z3.If(hi==1<<k,ghost[0],ghost[k])) for k in range(1,13)]
    for j,row in enumerate(rows):
        a,b=new(f'a{j}'),new(f'b{j}')
        if row[0] in aux:s.add(a==0,b==0)
        else:s.add(power2(a),power2(b),z3.ULT(a,b),a|b==chart[row[0]],a&1==0)
        def transform(v):
            if row[0] in aux:return v
            return (v&~(a|b|1))|z3.If(v&1!=0,a,bv(0))|z3.If(v&a!=0,b,bv(0))|z3.If(v&b!=0,bv(1),bv(0))
        for i,v in enumerate(shared,1):
            if i<n or j in group:s.add(chart[row[i]]==transform(v))
            else:s.add(chart[row[i]]&transform(ghost[0])==0)
    status=s.check()
    out={'status':str(status)}
    if status==z3.sat:
        m=s.model()
        partial={k:m.eval(v).as_long() for k,v in chart.items()}
        partial.update({k:1<<(13+i) for i,k in enumerate(sorted(aux))})
        pool={(1<<i)|(1<<j) for i,j in combinations(range(13),2)}
        available=iter(sorted(pool-set(partial.values())))
        full=[partial[k] if k in partial else next(available) for k in range(83)]
        assert len(set(full))==83
        out.update(chart=full,streams=forward_verify(rows,full,n,group))
    return out


if __name__=='__main__':
    src=Path('data/corpus.json');prior=Path('experiments/five_auxiliary_split.json')
    p=json.loads(src.read_bytes())['full']; rows=list(p.values()); g=list(range(9))
    control=solve(list(plant().values()),set(range(78,83)),4,g)
    assert control['status']=='sat'
    z=json.loads(prior.read_bytes())
    sets=[tuple(q) for k,options in z['rescues'].items() for q in options
          if all(len(set(col))==1 or set(q).isdisjoint(col) for j,col in z['columns'].items() if j!=k)]
    runs={}; results={}
    for q in sets:
        for n,exceptions in [(5,())]+[(6,x) for x in [(0,1),(0,2),(1,2),(3,5),(4,6,7,8),(0,1,2,3,5)]]:
            group=tuple(j for j in g if j not in exceptions)
            outputs={rows[j][n] for j in group}
            key=str((q,n,group))
            if len(outputs)>1 and outputs.intersection(q):
                results[key]={'status':'static conflict'};continue
            visible=set(x for row in rows for x in row[:n+1])
            sig=(tuple(sorted(visible.intersection(q))),n,group)
            if sig not in runs:
                r=solve(rows,set(q),n,group)
                runs[sig]={'q':q,'result':r}
            origin=runs[sig];r=origin['result']; result={'status':r['status']}
            if r['status']=='sat':
                # Transfer chart by renaming only labels absent from the fitted prefix.
                chart=r['chart'].copy()
                for old,newlabel in zip(sorted(set(origin['q'])-set(q)),sorted(set(q)-set(origin['q']))):
                    chart[old],chart[newlabel]=chart[newlabel],chart[old]
                assert {i for i,v in enumerate(chart) if v>=8192}==set(q)
                result.update(chart=chart,streams=forward_verify(rows,chart,n,group))
            results[key]=result
    print('sets',len(sets),'solves',[(k,v['result']['status']) for k,v in runs.items()],flush=True)
    out=dict(sets=sets,results=results,control=control,scope='Raw0 common reset, 5 static auxiliaries, all nine rows; 97/98 later equality columns constrain static membership only. All target exposed.',
             hashes={str(f):sha256(f.read_bytes()).hexdigest() for f in (src,prior,Path(__file__),Path(__file__).with_name('pair_header_nine_openings.py'))})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=1))
