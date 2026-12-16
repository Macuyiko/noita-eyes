"""Paired ablation of training-only transition/head masks in the frozen N1839 solver."""
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import tempfile

from spun_joint_fit import ROOT,decode,physical_rows,plant,reuse,spin


def adapter(code):
    # Compile a temporary instrumented copy. The unhinted arm executes
    # exactly the prior search with all move/head options enabled.
    edits=[
        ('public int Label,Depth,Forced=-1,Prev=-1;',
         'public int Label,Depth,Forced=-1,Prev=-1,LegalPairs=511; public ulong LegalHeads=(1UL<<60)-1;'),
        ('const int N=83;',
         'const int N=83; public static int[][] PairHints; public static ulong[][] HeadHints;'),
        ('foreach(var panel in data) {',
         'for(int panelId=0;panelId<data.Length;panelId++) { var panel=data[panelId];'),
        ('n=child;',
         'if(PairHints!=null){child.LegalPairs &= PairHints[panelId][t-start]; child.LegalHeads &= HeadHints[panelId][t-start];} n=child;'),
        ('n.Banks[i/20]|=One<<n.Chart[i];','if((n.LegalHeads&(1UL<<i))!=0)n.Banks[i/20]|=One<<n.Chart[i];'),
        ('if((n.Forced<0 || n.Forced==j) && (n.Banks[j]&d)!=0)',
         'if((n.LegalPairs&(1<<(3*Math.Max(0,n.Prev)+j)))!=0 && (n.Forced<0 || n.Forced==j) && (n.Banks[j]&d)!=0)'),
        ('if(u.Forced>=0 && j!=u.Forced)continue;',
         'if((u.LegalPairs&(1<<(3*Math.Max(0,u.Prev)+j)))==0 || (u.Forced>=0 && j!=u.Forced))continue;')]
    for before,after in edits:
        assert code.count(before)==1, before
        code=code.replace(before,after)
    return code


def main():
    here=Path(__file__).parent
    raw=(ROOT/'data/corpus.json').read_bytes()
    d=json.loads(raw);data=[d['full'][s] for s in d['names']]
    fit=here/'packet_class_returns.json'
    rows=spin(physical_rows(*json.loads(fit.read_bytes())['selected_rules']),1)
    planted,root=plant(data,1,rows,True)
    base=here/'SpunJoint.cs'
    original=sha256(base.read_bytes()).hexdigest()
    assert original==json.loads((here/'spun_joint_fit.json').read_bytes())['native_sha256']
    native=adapter(base.read_text())
    cmd="""
$ErrorActionPreference='Stop'
Add-Type -Path $env:FLOW_CODE -CompilerOptions /optimize+
Add-Type -Path $env:FIT_CODE -CompilerOptions /optimize+
$d=Get-Content $env:FIT_DATA -Raw | ConvertFrom-Json
$rows=[int[][]]$d.rows
$out=@(foreach($c in $d.cases) {
    $train=[int[][]]$c
    $flow=[SpunClassFlow]::Run($rows,$train,1)
    if(-not $flow.Consistent){throw 'inconsistent'}
    foreach($hint in @(0,1)){
        [SpunJoint]::PairHints=$null; [SpunJoint]::HeadHints=$null
        if($hint){[SpunJoint]::PairHints=$flow.Masks; [SpunJoint]::HeadHints=[ulong[][]]$flow.HeadsAtRead}
        foreach($prior in @($false,$true)){
            [SpunJoint]::Portfolio($rows,$train,1,100000,18400,[int[]](0,6,12,4),$prior)
        }
    }
})
ConvertTo-Json -InputObject $out -Depth 5
"""
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'SpunJoint.cs';path.write_text(native)
        case=Path(tmp)/'data.json'
        case.write_text(json.dumps(dict(rows=rows,cases=[data[:8],planted[:8]])))
        output=json.loads(subprocess.check_output(['pwsh','-NoProfile','-NonInteractive','-Command',cmd],
                          text=True,env=dict(os.environ,FIT_DATA=str(case),FIT_CODE=str(path),
                                             FLOW_CODE=str((here/'SpunClassFlow.cs').resolve()))))
    cases=[]
    reference=json.loads((here/'spun_joint_fit.json').read_bytes())['cases']
    for k,item in enumerate(output):
        on=bool((k//2)%2);prior=bool(k%2);isplant=k>=4
        sample=planted if isplant else data
        name='sticky1' if isplant else 'eyes1'
        deck=item['Deck']
        lengths=[len(decode(deck,p,1,rows)) for p in sample]
        assert lengths[:8]==item['Replay']
        if not on:
            baseline=next(c for c in reference if c['name']==name and c['portfolio']
                          and c['persistence_prior']==prior)
            assert baseline['deck']==deck
        e5new=sum(not v for v in reuse(deck,sample,1,rows,150))
        cases.append(dict(name=name,hints=on,prior=prior,replay=lengths,e5_new_state_reads=e5new,
                          status=item['Status'],nodes=item['Visits'],deck=deck,deck_sha256=sha256(bytes(deck)).hexdigest()))
    return dict(corpus_sha256=sha256(raw).hexdigest(),
                rows_sha256=sha256(bytes(x for r in rows for x in r)).hexdigest(),
                base_sha256=original,adapter_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                augmented_sha256=sha256(native.encode()).hexdigest(),cases=cases)


if __name__=='__main__':
    print(json.dumps(main(),indent=2))
