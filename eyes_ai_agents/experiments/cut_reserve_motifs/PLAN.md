# Shared reversal decisions on nine-eye motifs

Take every length-nine window with at most six distinct eyes in each
N553 framing. Canonicalize by first appearance and keep the first raw
occurrence of each pattern. For each surviving (K,S), test each motif
with its own arbitrary entry deck and fixed binary class at each read
slot. Exhaust all 256 possible update words before the ninth read.
Each card must use one entry slot, different cards must use different
slots, and a read slot must always request the same update. A motif
with no witness excludes the parameters. Passing leaves joint replay open.

Use the symmetry x -> K-1-x modulo 83 to test reflected cuts once.
Use literal planted decks in advance, and audit target witnesses and
the reflected construction independently. Relabeling is an exact
invariance, not a statistical control. The whole corpus is exposed and
there is no predictive split. Stop each parameter at its first failure.
