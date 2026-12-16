"""Identify a sufficient subset of raw observations from an independently verified LRAT core."""
import itertools
import json
import subprocess
import sys
from pathlib import Path
from run import HERE,OLD,ROOT,IMAGE,TOOLS,sha

def main(ext):
    folder=HERE/'external' if ext else HERE
    original=ROOT/'experiments/naugam_eyes_sat' if ext else OLD
    report=json.loads((folder/'result.json').read_text())
    assert report['verified']
    cnf=original/'inputs/actual.cnf'
    base=['docker','run','--rm','--memory=20g','--mount',f'type=bind,source={TOOLS},target=/tools,readonly','--mount',f'type=bind,source={cnf.parent},target=/case,readonly','--mount',f'type=bind,source={folder},target=/out','--entrypoint','/tools/lrat-trim',IMAGE]
    for tag,args in [('trim',['/case/actual.cnf','/out/refutation.lrat','/out/core.lrat','/out/core.cnf'])]:
        with (folder/(tag+'.log')).open('wb') as f:
            rc=subprocess.run(base+args,stdout=f,stderr=subprocess.STDOUT,timeout=180).returncode
        assert rc==20 and 's VERIFIED' in (folder/(tag+'.log')).read_text()
    schema=json.loads((original/'actual_schema.json').read_text())
    p,d,s,k=schema['parameter']
    w=(p-1).bit_length()
    root=p*((1<<w)-p)+p*(p-1)//2*(4*w+1)
    onehot=3*k-3
    pre=k*w+p
    gates=8*w*k
    post=p+k*w
    stride=onehot+pre+gates+post
    edges=schema['edges']
    assert root+len(edges)*stride==schema['clauses']
    selected=set()
    used=0
    with cnf.open('rb') as original_stream,(folder/'core.cnf').open('rb') as core,(folder/'padded.cnf').open('wb') as padded:
        padded.write(next(original_stream))
        core_size=int(next(core).split()[3])
        lines=iter(core)
        want=next(lines,None)
        for j,line in enumerate(original_stream):
            padded.write(line if line==want else b'1 -1 0\n')
            if line!=want:
                continue
            used+=1
            if j>=root:
                edge,offset=divmod(j-root,stride)
                if onehot<=offset<onehot+pre or offset>=onehot+pre+gates:
                    selected.add(edge)
            want=next(lines,None)
        assert want is None and core_size==used
    # Keep original clause IDs; trimmed LRAT retains the original input numbering.
    with (folder/'padded-check.log').open('wb') as log:
        rc=subprocess.run(base+['/out/padded.cnf','/out/core.lrat'],stdout=log,stderr=subprocess.STDOUT,timeout=180).returncode
    assert rc==20 and 's VERIFIED' in (folder/'padded-check.log').read_text()
    paths=schema['paths']
    # Keep actual values along every shared path so independent panels with a
    # common reset realize the encoder's shared internal heads automatically.
    from collections import Counter
    freq=Counter(itertools.chain.from_iterable(paths))
    shared={e for e,v in freq.items() if v>1}
    keep=selected|shared
    data=json.loads((ROOT/'data/corpus.json').read_text())
    cells={n:[i+int(ext) for i,e in enumerate(path) if e in keep] for n,path in zip(data['names'],paths,strict=True)}
    ranges={}
    for n,mask in cells.items():
        intervals=[]
        for t in mask:
            if intervals and intervals[-1][1]==t: intervals[-1][1]+=1
            else: intervals.append([t,t+1])
        ranges[n]=intervals
    out=dict(checked_core_clauses=used,label_clause_edges=len(selected),shared_prefix_edges=len(shared),
             retained=sum(map(len,cells.values())),intervals=ranges,hashes={p.name:sha(p) for p in [folder/'core.lrat',folder/'core.cnf',folder/'padded.cnf',folder/'result.json',Path(__file__)]})
    (folder/'core.json').write_text(json.dumps(out,indent=2))
    print('Sufficient cells',out['retained'],{n:len(v) for n,v in cells.items()})
if __name__=='__main__':
    main('--external' in sys.argv)


