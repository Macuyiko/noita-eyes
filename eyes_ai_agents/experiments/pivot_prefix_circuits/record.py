import csv
import hashlib
import io
import json
from pathlib import Path
import re

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    r=json.loads((HERE/'result.json').read_bytes());p=json.loads((HERE/'preflight.json').read_bytes());a=json.loads((HERE/'audit.json').read_bytes())
    assert r['complete'] and a['status']=='PASS' and a['result_sha256']==sha(HERE/'result.json')
    phase=r['phases'][0];pa=a['phases'][0];assert sum(phase['final_depths'])==234
    table='\n'.join(f"|{i}|{x['status']}|{x['native_seconds']:.3f}|{sum(x['depths'])}|{x['variables']}|{x['clauses']}|" for i,x in enumerate(phase['trace']))
    known='\n'.join(f"|{x['source']}|{x['variables_checked']}|{x['clauses_checked']}|PASS|" for x in a['full_known'])
    text=f'''# N738: exact prefix circuits pass checks; unknown recovery fails

No physical key, actual fit, plaintext, language or construction exclusion.
Paired EXPOSED source737000:UNKNOWN_BUDGET after{phase['seconds']:.3f}s,
16native threads. Fresh738000and actual unrun. Goal remains unsolved.

## Scope and reason for changing inference

SAME N735/N737cipher:13cards/common identity initial head absorbed into chart,
two varying nonpivot positions i<j, unordered-pair output then0<-low<-high<-0,
five distinct static identity-update auxiliary inputs. No alphabet cap or crib.
All1036sole corpus cells, first symbols included, raw0based/header-inclusive/
half-open. Four hypothetical equal-input windows E2[40:71)~[75:106),
E4[58:90)~E5[59:91),E4[69:102)~W4[72:105),E1[34:50)~W1[34:50).
No observed isomorph is asserted to be plaintext.

N737's chart-prefix no-goods left659/670E1candidates failing by raw6. N738
instead adds exact state circuits through ALL first-failing panel cells, and
through both prefixes at word mismatches. These circuits rule out all charts
whose physical history fails within an unrolled prefix, rather than one tuple
of chart assignments. Direct exact pair geometry/S13actions/star closure and
one persistent CryptoMiniSat5.18.0solver retained. The base encoder and literal
replay helper are byte copies of frozen N737files. No extra card/chart gauge.

H[position,card] starts identity. Selected-position bits channel head entries
to the current eye's membership bits; pivot selection is forbidden. Prefix-OR
selects the two ordered positions. Low/high card muxes and guarded equalities
implement the literal three-cycle; auxiliaries copy state. Permutation invariant
follows inductively, so per-cell all-different is unnecessary. Available word
cells equate selected-position vectors; different auxiliary labels cannot match
under the already imposed static-auxiliary/raw-different normal premise.

## Paired unknown fit

|Native call|Status|Native seconds|Cells already unrolled|Variables|Clauses|
|---|---|---:|---:|---:|---:|
{table}

Three native SATcandidates, three exact prefix refinements. Final depths in
E1/W1/E2/W2/E3/W3/E4/W4/E5order `{phase['final_depths']}` sum234of1036cells.
Final80684variables/591228clauses. No full history passed. No physical word link
was yet available; the four geometric word maps were enforced in every solve.
The complete literal acceptance check always requires all physical input ties.
No target cells were silently dropped or accepted under a prefix-only criterion.

Native{phase['native_seconds']:.3f}s; construction/bootstrap
{phase['construction_bootstrap_seconds']:.3f}s, including bootstrap
{phase['bootstrap_seconds']:.3f}s. Whole phase includes model checks/refinement
and serialization. Same180s/16thread/default configuration as N737paired source,
no supplied-key hints/seed retries. Thread paths and the base true-constant unit
also differ; no isolated speed/cause claim or monotonic candidate-count comparison.
CryptoMiniSat Python API here exposes results/times, not CP-SAT presolve/branch
counters. Three returned SATmodels establish actual solving took place.

This is a failed unknown-positive gate. It neither excludes the recipe nor
supports another unchanged budget/unroll-schedule/encoding retry. The fresh
source and actual remain unrun as frozen. N735/N737/N738are distinct unsuccessful
recovery methods, not three independent pieces of evidence against the cipher.

## Verification

All168n4head/output choices:96legal/72illegal, native agrees. Every legal case
has the correct next head. Independent extra oracle checks all1152wrong next-
head bits are UNSAT. The local native oracle uses the frozen circuit; its
expected outcomes use a separate inverse-position derivation.

Twelve exposed N737tiny fixtures exhaust5040charts each. Same feasible counts
`{[x['feasible_charts'] for x in p['tiny']]}`; every native final SAT/UNSAT agrees.
Every feasible tiny chart retains a satisfying assignment after every prefix
extension and all available input ties. Every rejected tiny chart is natively
UNSAT when fixed against the refined circuit. No large UNSATcertificate claim.

Three supplied full keys pass ALL clauses and112word-cell links:

|Source index|Variables|Clauses checked|Independent valuation|
|---|---:|---:|---|
{known}

Indices0/1are exposed737000/1; index2fresh738000. Supplying these keys is a
feasibility/implementation check, not unknown recovery. The independent audit
uses a separately frozen N737inverse-position auditor for codec/base-variable
valuation, then independently fills every circuit variable. It checks all saved
native models against all prior clauses, their complete decoded circuit states,
all refinements/requested depths/link coverage, and known-key retention. It does
not independently regenerate the entire large CNF or certify a large UNSATproof.

Full inputs remain previously exposed. Source sampler preserves1036shape/all83/
no raw doubles/common opening/four input identities; full stutter profile differs.
No null-model/difficulty/p-value or historical-language claim. Exact corpus,
helper/code/source/key/base/chunk/model/candidate hashes are retained in JSON.

ResultSHA256 `{a['result_sha256']}`.
AuditorSHA256 `{a['auditor_sha256']}`.
Reference auditorSHA256 `{a['reference_auditor_sha256']}`.
Baseline verification checks consistency; it is not decryption evidence.
'''
    (HERE/'RESULTS.md').write_text(text,encoding='utf-8')
    ledger=ROOT/'ledger.csv';rows=list(csv.DictReader(io.StringIO(ledger.read_text(encoding='utf-8'))))
    if not any(x['id']=='N738' for x in rows):
        scope=(f"SameN735/73713cardtwo-read5staticaux/commonreset/all4hypotheticalwords/full1036. Newpersistent16thread exactBooleanphysicalprefixcircuits replacechartnogoods. PairedEXPOSED737000UNKNOWN180.233s175.679native,3SATcharts/3refinements234cells80684vars591228clauses0physicallinks0fullkeys; fresh738000actualUNRUN. "
               f"168alln4head/output96legal72illegal+1152wrongnextbitUNSAT+12all5040chartoracles/allfeasibleretention+3full1036keysevery~2.26Mclauses112ties independentvaluationPASS. NativeAPIhasnoinventedbranch/presolve. Noisolatedspeedcause/noexclusion/PT. ResultSHA256={a['result_sha256']}")
        with ledger.open('a',encoding='utf-8',newline='') as f:
            csv.writer(f).writerow(['N738','Persistent exact physical-prefix circuit refinement','UNRESOLVED',scope,'experiments/pivot_prefix_circuits/RESULTS.md','New identifying evidence or substantively different inference/construction; no unchanged time/unroll-schedule/encoding retries, known-key feasibility as unknown recovery, candidate counts as improvement, or UNKNOWN as exclusion.'])
        path=ROOT/'SHA256SUMS.txt';old=path.read_text(encoding='utf-8')
        new,n=re.subn(r'(?m)^[0-9a-f]{64}  ledger\.csv$',sha(ledger)+'  ledger.csv',old);assert n==1
        path.write_text(new,encoding='utf-8')
    print('N738 recorded; failed recovery gate, no actual fit')


if __name__=='__main__':main()
