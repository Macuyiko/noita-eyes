# Derived initial-order construction for a future separately frozen solver

This is a consequence of N84, not a new fitted result or decryption. GivenH
and bank membership, consider a token b's FIRSTselection in a panel. Let P
be the known set of prior distinct selected tokens INTHATBANK. The current
bank consists of those Ptokens at the front, followed by unselected tokens in
initial order. If Ais the already chosen prefix of the initial bank order and
b is chosen next, its first-selection distance is exactly

    r = 1 + |P| + |A minus P| = 1 + |A union P|.

All AandPsets exclude b. Thus appending b to a candidate initial order fixes
ALLof b's first-selection ranks simultaneously (at most one per panel), with
no per-card/time position variables. Repeated-token distances were already
fixed by the bank partition. The union of required left/right rank palettes
must fit the selector cap, charging a separate center slot if identity occurs.

A direct order search can append tokens, reject a prefix as soon as this union
exceeds the cap, and enforce any EXPLICIThypothesized equal-slot event classes
when their first-occurrence values become known. Its state must retain linked
class values; caching only assigned token sets would be unsound when equality
constraints exist. Budget UNKNOWNbranches must never be cached as exclusions.

This suggests a small direct completion primitive for a future bank-partition
search, replacing general integer ordering with set counts. Unknown bank/H
recovery, first-SATambiguity, language selection and historical meaning remain
unresolved. Any implementation needs a new frozen budget, exhaustive tiny
comparison, known-compatible full cases, independent physical replay and
complete reporting. No such search is executed or claimed in this note.
