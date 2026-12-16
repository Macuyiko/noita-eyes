"""Full physical known-text replay after the cheaper distance filters."""
from hashlib import sha256
from itertools import permutations
import json
import os
from pathlib import Path
import random
import subprocess
import tempfile

from spun_crib_constraints import inputs,plant
from spun_joint_fit import advance


def oracle(text,ct,rows):
    letters=sorted(set(text))
    for heads in permutations(range(60),len(letters)):
        lookup=dict(zip(letters,heads))
        chart=list(range(83));deck={};ranks={}
        for ch,x in zip(text,ct):
            h=lookup[ch];pos=chart[h]
            if deck.get(pos,x)!=x or ranks.get(x,pos)!=pos:
                break
            deck[pos]=x;ranks[x]=pos
            chart=advance(chart,rows[h//20])
        else:
            return True
    return False


def truth_patterns(text,rows):
    letters=sorted(set(text))
    patterns=set()
    for pair in permutations(range(60),len(letters)):
        lookup=dict(zip(letters,pair));chart=list(range(83));codes={}
        pattern=[]
        for ch in text:
            h=lookup[ch];slot=chart[h]
            pattern.append(codes.setdefault(slot,len(codes)))
            chart=advance(chart,rows[h//20])
        patterns.add(tuple(pattern))
    return patterns


def canonical_words(n):
    def extend(prefix,k):
        if len(prefix)==n:
            yield prefix
        else:
            for v in range(k+1):
                if not prefix or prefix[-1]!=v:
                    yield from extend(prefix+(v,),max(k,v+1))
    yield from extend((),0)


def run():
    raw,panels,rows,q,sources=inputs()
    here=Path(__file__).parent
    previous=here/'spun_crib_constraints.json'
    jobs=[];original=[]
    def add(key,text,ct,cap):
        codes=sorted(set(text))
        jobs.append(dict(pt=[codes.index(c) for c in text],ct=ct,cap=cap))
        original.append((key,text,ct))
    for i,(pt,ct) in enumerate([('ABABA',[0,1,0,2,1]),('ABAB',[0,1,0,1]),('ABA',[0,0,1]),
                                ('AAAA',[0,1,2,3]),('AABBA',[0,1,2,0,1])]):
        add(f'oracle/{i}',pt,ct,5000)
    truths={}
    for text in ('ABABBA','AAABBAB','BABAABA'):
        truths[text]=truth_patterns(text,rows)
        for k,ct in enumerate(canonical_words(len(text))):
            add(f'pattern/{text}/{k}',text,ct,5000)
    for i,(mode,source) in enumerate(sources.items()):
        text=source[3:106]
        add('plant/'+mode,text,plant(text,rows,1841+i),4000)
    for key,rec in json.loads(previous.read_bytes())['results'].items():
        mode,p,kind=key.split('/')
        ct=panels[p][1:]
        if kind=='rotated':
            ct=ct[len(ct)//2:]+ct[:len(ct)//2]
        for off in rec['survivors']:
            add(f'{key}/{off}',sources[mode][off:off+len(ct)],ct,400)
    native=here/'SpunKnownHeads.cs'
    cmd="""
$ErrorActionPreference='Stop'
Add-Type -Path $env:CRIB_CODE -CompilerOptions /optimize+
$d=Get-Content $env:CRIB_DATA -Raw | ConvertFrom-Json
$rows=[int[][]]$d.rows
$pts=[int[][]]::new($d.jobs.Count);$cts=[int[][]]::new($d.jobs.Count)
for($i=0;$i -lt $d.jobs.Count;$i++){ $pts[$i]=$d.jobs[$i].pt; $cts[$i]=$d.jobs[$i].ct }
$out=[SpunKnownHeads]::Batch($rows,$pts,$cts,[int[]]$d.jobs.cap)
foreach($budget in @(8000,80000)) {
  $ids=@(for($i=0;$i -lt $out.Length;$i++){if($out[$i].Status -eq 'UNKNOWN'){$i}})
  if(!$ids.Length){break}
  $p=[int[][]]::new($ids.Length);$c=[int[][]]::new($ids.Length);$limits=[int[]]::new($ids.Length)
  for($j=0;$j -lt $ids.Length;$j++){ $p[$j]=$pts[$ids[$j]]; $c[$j]=$cts[$ids[$j]]; $limits[$j]=$budget }
  $retry=[SpunKnownHeads]::Batch($rows,$p,$c,$limits)
  for($j=0;$j -lt $ids.Length;$j++){ $out[$ids[$j]]=$retry[$j] }
}
ConvertTo-Json -InputObject $out -Depth 5
"""
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/'crib.json'
        p.write_text(json.dumps(dict(jobs=jobs,rows=rows)))
        output=json.loads(subprocess.check_output(['pwsh','-NoProfile','-NonInteractive','-Command',cmd],
                    text=True,env=dict(os.environ,CRIB_CODE=str(native.resolve()),CRIB_DATA=str(p))))
    assert len(output)==len(jobs)
    results=[];checked=0;positive=0
    for (key,text,ct),res,job in zip(original,output,jobs):
        if key.startswith('oracle'):
            assert res['Status']==('SAT' if oracle(text,ct,rows) else 'NO')
        if key.startswith('pattern'):
            ok=tuple(ct) in truths[text]
            assert res['Status']==('SAT' if ok else 'NO')
            checked+=1;positive+=int(ok)
        if key.startswith('plant'):
            assert res['Status']!='NO'
        if res['Status']=='SAT':
            mapping=dict(zip(sorted(set(text)),res['Heads']))
            assert len(set(mapping.values()))==len(mapping) and sorted(res['Deck'])==list(range(83))
            deck=res['Deck']
            for c,x in zip(text,ct):
                h=mapping[c]
                assert deck[h]==x
                deck=advance(deck,rows[h//20])
        if not key.startswith('pattern'):
            results.append(dict(key=key,status=res['Status'],nodes=res['Nodes'],initial_cap=job['cap'],
                                heads=res['Heads'],deck=res['Deck']))
    head_matches={}
    for i,rec in enumerate(rec for rec in results if rec['key'].startswith('plant/')):
        n=len(rec['heads'])
        true=random.Random(1841+i).sample(range(60),n)
        head_matches[rec['key']]=[sum(x==y for x,y in zip(true,rec['heads'])),n]
    assert panels['E3'][91]==panels['E3'][110]==63
    assert sources['literal'][41+91]==sources['literal'][41+110]=='t'
    return dict(corpus_sha256=sha256(raw).hexdigest(),
                rows_sha256=sha256(bytes(x for r in rows for x in r)).hexdigest(),
                filter_sha256=sha256(previous.read_bytes()).hexdigest(),
                native_sha256=sha256(native.read_bytes()).hexdigest(),code_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                retry_caps=[8000,80000],exhaustive_patterns=checked,positive_patterns=positive,
                plant_heads_matching_generator=head_matches,
                e3_offset41_contradiction=dict(raw=[91,110],card=63,letter='t',gap=19),
                results=results)


if __name__=='__main__':
    print(json.dumps(run(),indent=2))
