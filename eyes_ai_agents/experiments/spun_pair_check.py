"""Pair projections followed by occupied-slot matching conditional on two root cards."""
from base64 import b64decode
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import tempfile

from packet_class_returns import ROOT, physical_rows
from spun_packet_roots import spin
from private_clock_two_blocks import matching


def relations(rows,data,start,pairs):
    cs=Path(__file__).with_name('SpunPair.cs').resolve()
    cmd="""
$ErrorActionPreference='Stop'
Add-Type -Path $env:PAIR_SOURCE -CompilerOptions /optimize+
$d=Get-Content $env:PAIR_INPUT -Raw | ConvertFrom-Json
$solver=[SpunPair]::new([int[][]]$d.rows,[int[][]]$d.panels,$d.start)
foreach ($p in $d.pairs) { [Convert]::ToBase64String($solver.Allowed($p[0],$p[1])) }
"""
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'input.json'
        path.write_text(json.dumps(dict(rows=rows,panels=list(data.values()),start=start,pairs=pairs)))
        output=subprocess.check_output(['pwsh','-NoProfile','-NonInteractive','-Command',cmd],
                                      text=True,env=dict(os.environ,PAIR_SOURCE=str(cs),PAIR_INPUT=str(path)))
    masks=[int.from_bytes(b64decode(line),'little') for line in output.splitlines() if line.strip()]
    assert len(pairs)==len(masks)
    return dict(zip(pairs,masks))


def check(rows,data,start):
    a,b=66,5
    rest=sorted(set(range(83))-{a,b})
    pairs=[(a,b)]+[(s,x) for s in (a,b) for x in rest]
    masks=relations(rows,data,start,pairs)
    full=(1<<83)-1
    slices={k:[(v>>(83*i))&full for i in range(83)] for k,v in masks.items()}
    good=0
    witness=None
    before=masks[a,b].bit_count()
    for i,opts in enumerate(slices[a,b]):
        while opts:
            bit=opts&-opts
            opts-=bit
            j=bit.bit_length()-1
            dom={x:slices[a,x][i]&slices[b,x][j] for x in rest}
            if not all(dom.values()):
                continue
            dom[a]=1<<i
            dom[b]=1<<j
            deck=matching(dom,83)
            if deck is not None:
                good+=1
                if witness is None:
                    witness=deck
    return dict(anchor_assignments=before,matching_survivors=good,witness=witness)


def main():
    path=ROOT/'data/corpus.json'
    data=json.loads(path.read_bytes())['full']
    fit=Path(__file__).with_name('packet_class_returns.json')
    rows=spin(physical_rows(*json.loads(fit.read_bytes())['selected_rules']),1)
    # Independent exhaustive three-step oracle with two diverging final
    # ciphertexts. Assign all possible hidden classes at an untracked read.
    panels={'p':[1,42,2],'q':[1,42,1]}
    rel=relations(rows,panels,0,[(1,2)])[1,2]
    for x in range(83):
        for y in range(83):
            expected=False
            if x!=y and x<60:
                r=rows[x//20]
                expected=any(s[r[x]]<60 and s[r[y]]<60 for s in rows)
            assert bool((rel>>(83*x+y))&1)==expected
    target={start:check(rows,data,start) for start in (0,1)}
    return dict(corpus_sha256=sha256(path.read_bytes()).hexdigest(),
                code_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                native_sha256=sha256(Path(__file__).with_name('SpunPair.cs').read_bytes()).hexdigest(),
                rows_sha256=sha256(bytes(x for r in rows for x in r)).hexdigest(),
                coordinates='zero-based, header-inclusive. Common root just before raw[start].',
                cases=target)


if __name__=='__main__':
    print(json.dumps(main(),indent=2))
