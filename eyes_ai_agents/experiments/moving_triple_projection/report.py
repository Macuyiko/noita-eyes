"""Write concise receipts for frozen N719--N721; does not run searches."""
import csv
import hashlib
import io
import json
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[2]
SPECS=[
 ('N719','moving_triple_recovery','Full nine-card head histories and sparse last-occurrence tile transport',
  'All 1,036 cells have explicit nine-card head permutations. Each selected position triple is stably extracted; the emitted tile moves to the previous blank. Its next destination is the blank left at its last occurrence. Four assumed repeated input words tie command masks. One common identity head and arbitrary common initial tile board; 80 allowed commands. No language or letter map.'),
 ('N720','moving_triple_transport','Static initial-slot transport with shared input bits',
  'The same complete N719 physical model. Ciphertext precomputes initial-slot edges u->v: q[u] is the previous blank and q[v] the target. These static key addresses replace dynamic blank variables. Equal-input cells share their full nine-bit selector vector. This changes inference, not the construction or equality hypotheses.'),
 ('N721','moving_triple_projection','Projected S9 triple geometry followed by complete physical frame validation',
  'Ciphertext determines initial-slot token edges. Each hypothesized repeated input word requires one S9 card permutation between the two head histories, inducing partial maps on their static triple addresses. Master fits the complete 84-triple chart and four card permutations, breaking only global S3 x S6 card-name gauge. A proposed chart requires full physical replay over up to 4,320 initial head frames; at most eight complete charts per phase. Geometry alone is not a physical key.'),
]


def main():
    ledger=ROOT/'ledger.csv'; rows=list(csv.DictReader(io.StringIO(ledger.read_text(encoding='utf-8-sig'))))
    known={r['id'] for r in rows}
    for ident,folder,title,model in SPECS:
        base=ROOT/'experiments'/folder
        if not (base/'audit.json').exists(): continue
        result=json.loads((base/'result.json').read_text()); audit=json.loads((base/'audit.json').read_text())
        assert result['complete'] and audit['status']=='PASS'
        digest=hashlib.sha256((base/'result.json').read_bytes()).hexdigest(); assert digest==audit['result_sha256']
        projected=ident=='N721'
        table=[]
        for phase in result['phases']:
            if projected:
                fits=[r['fit'] for r in phase['phase']['trace']]; status=phase['phase']['status']; seconds=phase['phase']['seconds']
            else:
                fits=[phase['fit']]; status=fits[0]['status']; seconds=fits[0]['seconds']
            table.append(f"| {phase['name']} | {status} | {seconds:.3f} | "+', '.join(str(f['search_start_seconds']) for f in fits)+' | '+', '.join(str(f['branches']) for f in fits)+' | '+', '.join(str(f['conflicts']) for f in fits)+' |')
        text=f'''# {ident}: {title}

**{audit['actual_verdict']}. No actual key, plaintext or language recovered.**

## Frozen model and scope

{model}

Sole actual corpus: `data/corpus.json`, all 1,036 symbols. Coordinates are
zero-based, header-inclusive, half-open. First symbols are ordinary emissions
under this model; their actual function is unestablished. Four input-word
equalities are hypotheses: E2[40:71)~E2[75:106), E4[58:90)~E5[59:91),
E4[69:102)~W4[72:105), E1[34:50)~W1[34:50). They are not ciphertext facts.
Read PLAN.md for the pre-evaluation model, falsifier and budget.

## Search and recovery gate

Each actual/control phase had a nominal 180-second budget, 16 workers,
no hints and default presolve. Recorded phase time includes model/solver
shutdown overhead; native termination can overrun the requested limit.
Actual was evaluated first, then the same two full-length exposed N718
positive sources (718000/718001), with their keys withheld in recovery.
They preserve panel lengths, the first-three-symbol profile, all four
input-word ties, all 83 output symbols and no adjacent equal outputs.
All data were previously exposed: there is no blind prediction split.
Search seed: {721 if projected else 719}. Driver elapsed: {result['seconds']:.3f}s.

| Phase | Status | Phase seconds | Search begins (s) | Branches | Conflicts |
| --- | --- | ---: | --- | ---: | ---: |
'''+ '\n'.join(table)+f'''

Both unknown-key recovery controls passed: **{audit['both_recovery_controls_pass']}**.
Supplying the known source keys/charts passes both full physical replays;
this validates bindings and does not demonstrate unknown-key recovery.
Tiny calibration cases: {audit['tiny_cases']}. The separate stdlib auditor
checks input/code/log hashes, literal transport, solution constraints and
complete positive replay/inverse paths; see audit.json and audit.py.

UNKNOWN does not exclude the family or refute the word hypotheses. Increasing
runtime alone is not an identified recovery strategy. No fitted language
objective, key or plaintext score is claimed.

## Exact receipts

Result SHA-256: `{digest}`.
Auditor SHA-256: `{audit['auditor_sha256']}`.
Exact input, source, code and model hashes are in result.json and the per-fit
JSON receipts. All search logs retain presolve/search diagnostics. No old
workspace code is executed.
'''
        if projected:
            text+='''
## Projection limitation identified after launch

The word maps leave some initial-slot tokens unconstrained geometrically:
actual [10,36,39,59,60]; source 718000 [9,56,58]; source 718001
[7,17,39,51,56,59,60,61,82]. A returned complete chart makes arbitrary
choices for these fillers. Eight full charts could therefore mainly explore
filler completions rather than eight materially different active geometries.
The frozen run is retained unchanged. A future completion search must treat
these free assignments explicitly and be calibrated separately. This is a
potential limitation, not an explanation established by the timeout.
'''
        (base/'RESULTS.md').write_text(text,encoding='utf-8')
        if ident not in known:
            scope=f"Full1036/commonreset/80command moving-triple blank construction; four hypothetical word ties. All actual and both withheld-key positive phases inconclusive; 16workers nominal180s each, search-start/branches/conflicts retained. Supplied full keys/charts and tiny calibrations PASS, not unknown recovery. No key/plaintext/exclusion. ResultSHA256={digest}"
            entry=dict(zip(rows[0].keys(),[ident,title,'OBSERVED',scope,f'experiments/{folder}/RESULTS.md','New identifying constraint or materially different inference with unknown-key positive recovery; no unchanged timeout campaign or UNKNOWN exclusion.']))
            stream=io.StringIO(newline=''); writer=csv.DictWriter(stream,fieldnames=list(rows[0]),quoting=csv.QUOTE_ALL,lineterminator='\r\n'); writer.writerow(entry)
            with ledger.open('a',encoding='utf-8',newline='') as f: f.write(stream.getvalue())
            known.add(ident)
        print(ident,digest)
    manifest=ROOT/'SHA256SUMS.txt'; digest=hashlib.sha256(ledger.read_bytes()).hexdigest()
    content=manifest.read_text(); content,count=re.subn(r'(?m)^[a-f0-9]{64}(?=  ledger\.csv$)',digest,content)
    assert count==1
    manifest.write_text(content,encoding='utf-8',newline='\n')


if __name__=='__main__': main()
