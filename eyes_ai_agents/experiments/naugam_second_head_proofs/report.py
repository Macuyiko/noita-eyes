"""Register the independently audited case split after all workers terminate."""
import json
from pathlib import Path
import sys
from check import HERE,ROOT,load
sys.path.insert(0,str(ROOT/'experiments/suffix_ring_tempering'))
from register import register,sha

def main():
    final=load(HERE/'final.json')
    widths=final['widths']
    still=final['width39_remaining_root5']
    checked=final['width39_checked_groups']
    excluded=max(int(k) for k,v in widths.items() if not v)
    rows='\n'.join('| '+str(k)+' | '+(', '.join(map(str,widths[str(k)])) or 'none')+' |' for k in [37,38,39,40,41])
    text=f'''# Encrypted headers force a wide contiguous read window for Naugam D33 S8

With every first cell encrypted and one shared 83-card starting permutation, front widths through {excluded} are impossible. The model emits deck[h], swaps h with h+33 modulo 83, and moves the cards right by eight slots. Heads may be chosen independently at every cell. No plaintext equality, crib, language or requirement to use each input is assumed. This is a bound on the width of the contiguous set of permitted slots. It does not count how many distinct head positions a hypothetical word uses inside a wider window.

| Front width | Remaining zero-based positions for the second input |
|---|---|
{rows}

A remaining position represents an unresolved case. At width 39 the final third-card split verified {checked} of its ten buckets. The surviving candidate root slots for card 5 are {still}. At width 41 the previous N862 full native UNSAT report remains a separate result. No full 41-slot ordinary-header exclusion is claimed. N1010 already certified the external-header branch at this setting.

## Why the position split covers every deck

The nine first ciphertext symbols differ. Each second ciphertext symbol is 66. Each first move swaps its selected slot with a distinct passive partner slot at +33. At most one first move could passively touch 66. If one did, the untouched panels would see 66 at that first head plus 41 modulo 83, outside the ordinary read window. The touching first move also cannot emit 66. Thus all nine second reads use one position q in 0..40, and 66 begins in root slot q-8 modulo 83. The cover/ proof independently checks this implication on a subset of the original N862 clauses for the first two cells of each panel. Excluding all 41 cases there is already unsatisfiable.

For each q the first pass appended exactly 16 unit clauses to the byte-pinned N862 formula. Nineteen cases have independently verified LRAT refutations. The remaining 22 were given a separate representation with explicit root card-to-slot equalities and third-input implications. Card 5 follows the header rotation unless the first swap passively touches it. The known second head q then determines exactly where it moves. This yielded six further checked refutations. Algebra and literal deck tracking agreed in 136161 three-card cases, and the independent checker validates the generated transport clauses against 331290 legal panel-local cases. These arithmetic implications and root bijection are model-conditional additions to the Boolean formula.

## Translation of a root and its input positions

If a key with front width k works, move every card in its starting deck t slots right and add t to every input position. The two swaps still use the same relative offset, and rotation commutes with this translation. Every observed symbol is identical. At a larger permitted width L, this works for every integer t from 0 to L-k. A proposed second input q at width k therefore requires all positions from q through q+L-k to remain possible at width L. One verified contradiction anywhere in that interval excludes q at width k. The finite coverage table in translations.json records a specific proof case for each eliminated position. Literal encryption independently reproduces 861 full-length planted translations.

The width-39 and width-40 cases use the original CNF plus their branch units and negative selectors for every head outside the respective window. For the residual width-39 q=22 case, eight or more first swaps leave 5 untouched. This restricts its possible root positions; literal forward and scalar checks reproduce the bucket coverage. Conditional third-head restrictions for every panel are supersets of physically viable heads in the respective bucket.

## Data and controls

All 1036 cells from data/corpus.json were included, with prior exposure. Coordinates are raw, zero-based, header-inclusive, half-open. This is a feasibility proof and uses no held-out score. Planted full-length examples cover all 41 second-head values and were physically decoded. Both endpoint fixtures passed all 3372038 original clauses and all 16 branch units. All checked refutations passed lrat-trim twice, including against the exported trimmed LRAT files. The per-case cap was 120 solver seconds of wall time, one CPU per case; checker time was additional. Timeouts produced no exclusions. audit.json, translations.json and final.json pin input hashes, evidence and coverage. No plaintext or historical mechanism has been identified.
'''
    (HERE/'RESULTS.md').write_text(text)
    register('N1011',['N1012','Checked ordinary-header second-head partitions and shifted read-window exclusions','OBSERVED',
          f'All1036 raw0 included D33 rightS8 arbitrary common root, free PT. Checked 41-way opening coverage; 19 original plus 6 transport LRAT branches verified. Translation and width-specific proof cases eliminate all contiguous widths <= {excluded}. Width41 retains 16 unresolved second heads, width40 retains 5; width39 third buckets {checked}/10 verified. Positive controls and independent clause and geometry audits. FinalSHA256='+sha((HERE/'final.json').read_bytes()),
          'experiments/naugam_second_head_proofs/RESULTS.md','Subset coverage only; cap is UNKNOWN. Width bounds do not imply a minimum number of distinct plaintext characters.'],HERE,'final.json')
if __name__=='__main__':main()
