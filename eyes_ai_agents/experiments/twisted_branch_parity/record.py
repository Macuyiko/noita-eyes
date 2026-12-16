import csv
import hashlib
import io
import json
from pathlib import Path
import re

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    r=json.loads((HERE/'result.json').read_bytes());a=json.loads((HERE/'audit.json').read_bytes())
    assert a['status']=='PASS' and a['result_sha256']==sha(HERE/'result.json')
    table='\n'.join(f"|{int(k)&1}|{(int(k)>>1)&1}|{(int(k)>>2)&1}|0|{v}|" for k,v in sorted(a['admissible_masks'].items(),key=lambda kv:int(kv[0])))
    source_rows=[]
    for s in r['sources']:
        dom=[len(dict(zip(s['rows'][p][i:i+l],s['rows'][q][j:j+l]))) for p,i,q,j,l in [(2,40,2,75,31),(6,58,8,59,32),(6,69,7,72,33),(0,34,1,34,16)]]
        source_rows.append(f"|{s['seed']}|{s['attempt']}|{s['stutter_trials']}|{s['relative_parities']}|{dom}|{list(map(len,s['census']['components']))}|")
    text=f'''# N741: physical parity forces the E2 relative shuffle to be odd

**Conditional new deduction, not a decryption:** in the specific N740physical
prototype, E2[40:75)contains35normal-pair commands, so the card permutation
relating the two E2passages MUSTbe odd. N740's geometry fitter did not use this
physical prefix relation. No actual chart, key, plaintext or family exclusion.

## Observation, deduction, hypothesis

Observation from the sole full1036corpus: the four selected raw partial maps
have one connected68-label component; EVERYcell in E2[40:75)uses a label in it.
No ciphertext isomorph is here established to be a repeated plaintext word.

Model: N740CONSTRUCTION.md, pair readout reversed if deck odd. Every normal
pair command applies a3cycle then fixed swap, hence is odd; diagonal commands
apply2swaps and auxiliaries do nothing, hence are even. Of83outputs,72are normal
off-diagonal pairs,9diagonal,2aux. Each common-input relative action preserves
branch type. Since the other branches total11labels, the68component is normal.

Deduction under this model and the same four equal-input hypotheses: every
one of35intervening commands toggles parity. Thus relative E2card action odd.
This SAME-PANELdeduction does not require common reset across different panels
or an interpretation of the first symbol. Other prefix equations do assume the
common-reset recipe and the documented emit-before-update convention.

For each window j, b_j equals XOR of normal-branch indicators in the two entry
prefixes. Indicators must be constant on the observed map graph components,
and exactly72labels are normal. A weight/parity DPcounts these classifiers
exactly; an independent component-subset enumeration agrees.

793classifiers before the stutter requirement;407have odd stutter action and
are impossible by N740's8fixed-output bound. The remaining386fall into:

|E2 self bit0|E4/E5 bit1|E4/W4 bit2|E1/W1 stutter bit3|Branch classifiers|
|---:|---:|---:|---:|---:|
{table}

Counts are ONLYbranch classifications, not feasible charts, raw keys, plaintexts
or probabilities. N739's all-even ordinary-action exclusion removes NOadditional
classifiers: bit0is already always1. Do not count these as independent evidence.
The same raw coordinates and all four word hypotheses are retained; no softened
equalities, alphabet cap, hidden cell removal or actual optimizer is involved.

## Full physical examples, not just arbitrary relative maps

Two sources are generated with known83-label charts and all1036cells. The first
3commands produce9distinct headers/common[66,5]; inverse commands restore the
head, identity loops pad to33. E1aux versusW1diagonal1at33creates a3cycle before
the common stutter word. CTstutter equality pattern is explicitly conditioned
to match the actual16-cell pattern:13domain labels,10fixed and moved paths of
3and2vertices. Eight fixed labels are normal and two auxiliary. This is a
structural test construction, NOT natural text, a candidate key or independent
historical evidence. The same generation caps are used for both sources; no
post-evaluation resampling. Prefix identity loops create additional structure.

|Seed|Outer attempt|Stutter trials|Parity bitmask|Full map domain sizes|Graph component sizes|
|---|---:|---:|---:|---|---|
'''+ '\n'.join(source_rows)+f'''

Other three window patterns and main-component size are NOTforced to match;
the largest components are63/60versus actual68. Future tests must use these
sources' full graphs, not force a fabricated68-label fixture. Source masks2/7
show different physically realized parity profiles. The source with even E2
action has non-normal events in its own interval; do not impose the actual
35normal-cell deduction on unrelated controls.

Independent inverse-position audit replays2072forward/decode/rewind cells,
all input ties, every relative card/output action, common header, resync and
stutter topology, and retains each true normal classifier in its exact DP.
All83symbols occur with no raw adjacent duplicates. Separate brute enumeration
matches actual and both control DPcounts;256tiny component/weight/parity oracles
pass. Changing one expected pair command to a diagonal while preserving the
entire CT/key is correctly rejected. No native solver/search or language model.

Coordinates zero-based/header-inclusive/half-open; source command cells and
actual CTcells explicitly distinguished. All actual data exposed; no holdout,
statistical significance or message-recovery claim. Generation took
{r['seconds']:.3f}s; no UNKNOWN-as-exclusion issue.

ResultSHA256 `{a['result_sha256']}`.
AuditorSHA256 `{a['auditor_sha256']}`.
Input/key/command/code hashes retained in result.json and full source artifacts.
The next justified question is joint all83-label chart/branch inference with
these physical parity equations, calibrated on full physical sources. Another
unchanged N740geometry timeout would not use this information.
'''
    (HERE/'RESULTS.md').write_text(text,encoding='utf-8')
    ledger=ROOT/'ledger.csv';rows=list(csv.DictReader(io.StringIO(ledger.read_text(encoding='utf-8'))))
    if not any(x['id']=='N741' for x in rows):
        scope=(f"SpecificN740physicalprototype newprefixcocycle:normalpairmovesodd/diagauxeven. All35actualE2[40:75)cellsinforced68normalcomponent=>selfrelativeMUSTodd; 793componentclassifiers->386stutter-even masks1:97/3:93/5:99/7:97, NOTkey/chart/PTcounts. N739adds0pruningbit0alreadyodd. "
               f"Twofull1036physicalsources741000/1all83/nodoubles/commonopening/all4inputties/stutter13domain10fixed paths3+2, explicitCTconditioning/resync, components63/60NOTactual68. Independent2072codec-relativeparity/truthclassifier+3completecomponentenumerations+256tinyoracles/wrongbranchmutation PASS. Noactualfit/exclusion/PT. ResultSHA256={a['result_sha256']}")
        with ledger.open('a',encoding='utf-8',newline='') as f:
            csv.writer(f).writerow(['N741','Exact physical branch-parity census and full prototype controls','OBSERVED',scope,'experiments/twisted_branch_parity/RESULTS.md','Joint complete chart/type/physical prefix parity inference using full controls; not 386classifiers as keys, actualodd constraint forced on unrelated controls, arbitrary-geometry fixtures as physical recovery, or unchanged time/seed retries.'])
        manifest=ROOT/'SHA256SUMS.txt';old=manifest.read_text(encoding='utf-8');new,n=re.subn(r'(?m)^[0-9a-f]{64}  ledger\.csv$',sha(ledger)+'  ledger.csv',old);assert n==1;manifest.write_text(new,encoding='utf-8')
    print('N741 recorded; conditional odd E2 action, no plaintext')


if __name__=='__main__':main()
