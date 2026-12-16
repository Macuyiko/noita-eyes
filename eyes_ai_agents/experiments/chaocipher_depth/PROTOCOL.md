# N29 — applicability of published short-depth Chaocipher key recovery

## Literature boundary and question

Lasry (2018), chapter8, sections8.4.1–8.4.2, Algorithm9, proposes a ciphertext-
only divide-and-conquer attack: hold initial RIGHT alphabet straight, search
initial LEFT alphabet using Partial IC on the first n=8letters per message,
then solve a simple substitution. All swaps are examined, initial key chosen
from1000random candidates, multiple restarts. Table8.1reports sporadic success
with<=50messages and high success with60–80or more, for26letter classic
Chaocipher. That is a reported experimental regime, NOT a theorem that9Noita
panels cannot be solved. The same source warns that longer prefixes disrupt
the search landscape and reports failures in most cases above n=12.

Cache the source and extract ONLY chapter8, printed pages149–172 (PDF one-based
pages170–193). No cipher code from the source is executed. The PDF extractor's
initial typography-dependent chapter detection failed before any experiment;
it was corrected to verified PDF coordinates. No solver or target fit occurred.

Before implementing the optimizer, audit a stronger necessary identifiability
condition: even if an oracle supplied the TRUE expanded plaintext codes in all
scored prefixes, how many arbitrary initial LEFT keys remain indistinguishable?
This is a method-admissibility audit, not another numeric-wheel variant of N28.

## Model, exact claim and falsifier

Use exactly N28's coupled83state mechanics/nadir41, but allow ANY initial LEFT
ordering. Initial RIGHT is identity, with its label gauge absorbed by F as
proved/tested in N28. No known Noita plaintext, letter map or header exception.

Let S be the raw labels observed in the scored prefixes. If tau fixes S point-
wise, then replacing every label in initial LEFT by tau(label) leaves every
scored decoded code identical, with the same initial RIGHT. Proof by induction:
the current LEFT list is relabeled by tau; each observed raw symbol in S is
fixed, hence its index is unchanged; both positional updates and RIGHT states
are identical. Thus Partial IC, or ANY function of those decoded codes, ties.

There are at least (83-|S|)!such distinct initial LEFT keys. They are also
distinct modulo simultaneous circular rotation: the position of any one
observed fixed label is unchanged, so a nonzero rotation cannot equate them.
This is a lower bound, not an exact count of all IC-tied keys. Unseen-label
changes can alter later decodes when one of those labels is encountered.

Falsifier: any finite counterexample to identical scored codes under a raw-
label permutation fixing S invalidates the implementation/theorem, not the
cipher family. A key-generation prior or later-data fitting could remove this
ambiguity; neither is supplied by the unmodified arbitrary-key prefix objective.

Separately verify the population coincidence relation for homophonic expanded
codes: with character probability p_a and m_auniform carriers, code collision
probability=sum_a p_a^2/m_a, whereas character collision probability=sum_a p_a^2.
This differs from the monoalphabetic substitution IC invariance used in the
published last stage. Do not present a theoretical population value as the
finite-sample unbiased empirical IC.

## Data, frozen split, witnesses and controls

Sole analysis corpus data/corpus.json, ALL1036symbols loaded unchanged.
Coordinates zero-based, header-inclusive, half-open. This audit explicitly uses
first8symbols per panel (72cells) for method input, not N06's688cell training
split. Also report first12per panel (108cells), the source's stated upper-range
diagnostic, with NO selection of a better depth afterward. The remaining964/
928cells are continuation checks, not independent replications. All values were
previously exposed, so no blind-prediction claim.

For each depth, freeze keyA=identity and keyB=identity with the two smallest
unseen RAW labels swapped. This is a deterministic compatibility/ambiguity
witness, NOT a candidate historical key. Record both key hashes, exact prefix
codes/IC, observed/unseen labels, factorial/log2 lower bound, and first outside-
prefix divergence on complete streams. No key search or score optimization.

16global raw-renaming controls preserve ALL copies/equality/isomorph patterns,
histogram shapes, lengths, alphabet coverage and no doubles. Relabel keysA/B
with the same permutation; require the same ambiguity bound, prefix codes and
continuation divergence positions. This is an exact invariance/mechanics check,
not significance. Fit budget is ZERO equally for target and controls.

## Gates, recovery check, budget and stop

- 64tiny n5cases,2messages: first48use depths1/2; last16use depth5with all5raw
  labels explicitly present. Enumerate all120LEFT keys and count those
  producing the oracle prefix codes; verify at least unseen!indistinguishable
  keys, and exhaustively replay all permutations of unseen labels. Include
  cases with complete observed-label coverage, for which oracle codes uniquely
  recover the key; do not claim this is ciphertext-only recovery.
- 32full1036cell synthetic cases with fresh random LEFT keys and random expanded
  code streams: independently encrypt, permute all unseen-prefix labels by one
  cyclic shift, verify identical8-prefix codes and different full continuation.
  Record coverage; no text/key/seed replacement. These are synthetic mechanics,
  not language-calibrated recovery or Noita corpus substitutes.
- 32negative relabelings moving the FIRST observed raw label: with RIGHT held
  fixed the first code must differ. This detects a vacuous universal-invariance
  checker; no cipher/language exclusion follows.
- Exact right-label substitution invariance and the homophonic population
  counterexample are checked separately, using rational counts/probabilities.

Seed2026102728; tiny RNGbase; fullplantbase+100+i; controlpermutationbase+400+i.
Fixed budget64tiny complete oracles,32full synthetic pairs/negatives,2target
depths and16controls per depth. No hill climbing, actual partial-key search,
plaintext fit, alternative score or changed depth after evaluation. If the
method is not identifiable from these prefixes, preserve that result and do
not claim an arbitrary-key family exclusion or overall goal blocker.

Independent checker imports NO runner, optimizer or cipher implementation:
rebuild glyph-to-position updates, regenerate source/key/code/control hashes,
check every prefix tie, oracle lower bound, non-equivalent-key witness and
outside-prefix divergence on FULL streams. Record literal source excerpts/
page coordinates, input/key hashes, original reports, ledger and verify.py.
The full goal still requires an evidenced mechanism/key, all9meaningful
plaintext panels and independently distinguishing solution validation.
