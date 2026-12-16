# N720: static token transport and shared input bits, same exact N719model

Frozen2026-11-13 before evaluation. Apply known N632symbolic blank-token transport
to the NEW N718moving-triple rule; do not invent a new model or reuse old colour
constraints. N719's dynamic blank-address recurrence is exact but the solver
must infer head-derived mask aliases. Ciphertext determines those aliases directly.

Initially tilec is at initialtoken(c+1),blank at0. On emissionc, edgeu->v is
currentblanktoken u to currentlocation[c]=v; update location[c]=u,blank=v.
Thus every current and target blank address is ONE of the84initial key addresses:
q0=mask012,other83qvariables bijective othertriples. Beforehead first3mask=q_u;
selectedheadmask=q_v. No dynamic blank-mask variable or last-occurrence chain.
This is literal tile-swap bookkeeping, valid for any movement geometry; no group
or fixed-colour property is imposed. Verify against independent full physical
source keys, including every step's pre/post blank masks.

Also encode each hypothesized repeated input with one shared9bit selection
vector and one mask, rather than separate binary representations equated only
by their integer masks. This is exact variable identification, no new input
identities beyond the frozen4words. All1036cells remain modeled. All other
stable-partition head constraints,80allowedcommands/commonhead/commonboard
unchanged. No performance gain assumed before comparing complete runs.

Reuse same exposed N718sources718000/718001, same seed719,180second budget,
16workers/no hints/default presolve asN719 for actual and both unknown sources.
Separate small fixed-key32tests andfull supplied-key bindings; neither is key
recovery. Actual first, both source recoveries required for any exclusion claim.
UNKNOWN/timeouts remain inconclusive. No model patch/key/word exceptions after
evaluation. Positive keys independently replay all1036forward/decode/inverse,
full key/ties/head/blank geometry and transport. No meaning or uniqueness claim.

Raw0based/header-inclusive/half-open, all4word windows same asN719, sole actual
data/corpus.json unchanged/full1036, firstsymbols ordinaryemissions only under
the commonreset hypothesis. No language assumption, alphabet26or actualkey.
Save exact input/code/key/model/transport/log hashes, progress/search start/
branches/conflicts, audit/ledger/verify. No arbitrary per-letter permutation
tables or initial-board ordering scan. This is a paired inference change,
not a fresh cryptanalytic signal or native state carried across calls.
