import csv
import hashlib
import io
import json
from pathlib import Path
import re

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    r=json.loads((HERE/'result.json').read_bytes());a=json.loads((HERE/'audit.json').read_bytes())
    assert a['status']=='PASS' and a['result_sha256']==sha(HERE/'result.json')
    table=[]
    for x in r['results']:
        c=x['counts'];conditional=c.get('star',0)/(4096-c.get('normal_double',0))
        table.append(f"|{x['name']}|{x['normal_double_surviving_auxiliary']}/{x['auxiliary_choices']}|{c.get('normal_double',0)}|{c.get('star',0)}|{c.get('pass',0)}|{conditional:.2%}|")
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    abab=sum(row[i]==row[i+2] and row[i+1]==row[i+3] and row[i]!=row[i+1] for row in full.values() for i in range(len(row)-3))
    text='''# N736: a valid local pivot constraint, insufficient recovery evidence

No actual key, plaintext, language or mechanism exclusion. No solver fit run.

Exact scope: N635/N735 two variable nonpivot read positions, unordered-pair
emission, then0<-low<-high<-0, five static identity-update auxiliary labels.
All1036corpus symbols retained. Removing auxiliary outputs is conditional on
this particular recipe and keeps original raw coordinates in certificates.
The four repeated-input words remain hypotheses, used only to restrict which
labels could be static auxiliaries; no ciphertext isomorph is called plaintext.

## New necessary rule

In a sequence of normal pair outputs all sharing one card, a repeated pair must
end the sequence. To continue, the shared card must be the higher-position
selected card; otherwise it enters the unread pivot. Each continuation moves
it to a lower position. Once a pair has been used, its other card enters pivot
and on the next star move is placed ABOVE the shared card. It stays above
until selected again. That repeat puts the shared card in pivot, so a further
incident pair is impossible. Static auxiliaries do not change this argument.

For example, normal ABAB forces the identity pairs A and B to be disjoint.
This is stronger than the pre-existing rule that consecutive normal pair
outputs differ, including across intervening static auxiliary outputs.
It does not identify actual card endpoints or input letters.

## Pruning assessment

Each dataset gets4096uniform chart probes, no fitting or selected best chart.
Choose an eligible auxiliary5set uniformly, then a random bijection onto78
pairs, sorting auxiliary slot names. The probes satisfy auxiliary eligibility,
but NOT the full word-map or physical-history constraints. Fractions therefore
do NOT estimate the remaining word-compatible key space or give p-values.

|Dataset|Auxiliary choices surviving normal-double rule|Normal-double rejects|Additional star rejects|Pass|Star rejects among base survivors|
|---|---:|---:|---:|---:|---:|
'''+ '\n'.join(table)+f'''

All1287actual auxiliary choices survive the normal-double rule. The new rule
rejects1032/4096sampled actual charts, leaving3064. This is modest pruning
of this deliberately broad proposal distribution, with no demonstrated gain
on the harder joint recovery problem. It does not justify another unchanged
full unknown-key fit. Both complete supplied N735source keys pass.

Post-evaluation descriptive check: the raw corpus contains{abab}ABABwindows.
Thus that particularly simple pair-disjointness instance is not directly
available in raw consecutive cells. No parameters were changed using this fact.

## Verification and boundaries

Producer enumerates all length5normal-input words at n3..6, counts
`{r['tiny']}`, with no false rejection. Identity starts suffice by global card
renaming. An independent auditor imports no producer and instead intersects
pair masks over repeat intervals. It reproduces all12288chart verdicts, every
auxiliary-choice rejection and all input/key hashes. It also enumerates
157470length4words under every initial head at n3..5. Overlapping ABAB fails
all24relevant four-card initial orders; a disjoint ABAB physical history is
explicitly continued16steps. These checks support the stated induction, not
unknown key recovery. No new benchmark fixture replaces the actual corpus.

N735sources are reused, already exposed, full shape/all83/no raw adjacent
doubles/common opening/four word identities. Their full stutter profiles differ;
no difficulty/significance comparison is made. Equal4096proposal budgets only.
All positions zero-based/header-inclusive/half-open, except explicitly named
normal subsequence. No large native search or proof certificate involved.

ResultSHA256 `{a['result_sha256']}`. AuditorSHA256 `{a['auditor_sha256']}`.
The exact input/model/code/key/probe seed hashes are in result.json and audit.json.

Next: this rule may serve as a cheap necessary check, but another full search
needs substantially stronger identifying information or a different inference
principle. Do not reinterpret rejected random charts as rejected mechanisms,
or this modest unconditional pruning as a recovered plaintext alphabet.
'''
    (HERE/'RESULTS.md').write_text(text,encoding='utf-8')
    ledger=ROOT/'ledger.csv';rows=list(csv.DictReader(io.StringIO(ledger.read_text(encoding='utf-8'))))
    if not any(x['id']=='N736' for x in rows):
        scope=(f"ExactN635/735two-varying-read pairpivot+5staticaux: incident-card run cannotcontinueafterrepeatedpair; normalABAB=>disjoint. All1036conditionalauxsubsequence/rawcoords. "
               f"All1287actualaux5choices survivereusednormal-doubletest; newrule rejects1032/4096unfittedrandomcharts,3064pass, NOTword-compatible-spacefraction/pvalue/recovery. "
               f"Pairedsources equal4096budgets2truekeyspass. Exhaustive n3..6len5words+157470arbitraryheadlen4words+12288independentintervalchartchecksPASS. RawABAB{abab}postevaldescriptive. No fullfit/exclusion/PT. ResultSHA256={a['result_sha256']}")
        with ledger.open('a',encoding='utf-8',newline='') as f:
            csv.writer(f).writerow(['N736','Local star-run ordering obstruction for two-read pivot','OBSERVED',scope,'experiments/pivot_star_runs/RESULTS.md','Stronger identifying physical information or different calibrated inference; not modest unconditional chart pruning as feasible key-space estimate or another unchanged full fit.'])
        path=ROOT/'SHA256SUMS.txt';text=path.read_text(encoding='utf-8')
        text,count=re.subn(r'(?m)^[0-9a-f]{64}  ledger\.csv$',sha(ledger)+'  ledger.csv',text);assert count==1
        path.write_text(text,encoding='utf-8')
    print('N736 recorded; no actual key or exclusion')


if __name__=='__main__':main()
