# Linked-circle Naugam representation is exact; recovery gate failed

**UNKNOWN, no key or mechanism exclusion.** A different inverse representation
of the exact Naugam rule passes tiny exhaustive checks and known-key formula
evaluation, but fails to recover the first83-card planted key. Source1 and
actual/control fits are UNRUN. No plaintext, language or new compatible target
deck was recovered.

## What changed

N668 models a physical slot array read at an unknown head. Here the ciphertext
label c is the known array index. Since p=83 is prime and D!=0, replace physical
positions x by q=D^-1*x mod83. The swap at positions i/i+D becomes an adjacent
swap in q order. Remove the common rotation and keep a depth clock t; the
physical plaintext head is

```
i = (D*position[c] + t*S) mod83.
```

At emission, let a=previous[c], b=next[c], d=next[b]. The circular order
`a,c,b,d` changes to `a,b,c,d`. Update:

```
position[c], position[b] = position[c]+1 mod83, position[c]
next[a], next[b], next[c] = b,c,d
previous[b], previous[c], previous[d] = a,b,c
```

The initial positions are a permutation; initial successor positions differ by
one and previous/next are inverses. Exact adjacent swaps preserve all circle
and occupancy invariants. Global per-state AllDifferent constraints are therefore
unnecessary. This changes the inverse encoding, not the83! starting-key space.

The new model uses three ciphertext-indexed SMT arrays per shared prefix state.
It is distinct from the physical slot-array N668 and from N255's fixed input-card
identity/emit-neighbour rule. No causal speedup comparison is claimed: source
generation, equality policy and train split differ from N666-673.

## Frozen scope and source generation

Parameters p83,D33,S8,K41, one common arbitrary initial deck. Raw first cells
are external, explicitly leaving1027 payload cells from the sole1036-symbol
corpus. No plaintext equality windows, H1/H2/H3/H5, language or initial key order
are imposed. Identical ciphertext prefixes safely share states because the
model is deterministic and locally decodable from a common initial key.
Other parameters and K37 were not tested.

Two fresh sources805000/1 use newly random starting decks and random positional
heads assigned directly to the full payload-prefix tree. Sibling edges get
distinct sampled heads, preserving exactly the prefix topology. No optimizer,
resampling or coverage repair is used. Both have all83 labels overall and in
training, and all41 heads in training.

The split fits floor(4L/5) per payload panel:817 symbols, with210 reserved.
The source topology, including reserve, is conditioned on already-exposed target
data. It is not a pristine historical holdout. The keys and positional source
inputs are newly generated and kept out of blind fitting.

The first fitted key would be frozen, followed by a consistent training-only
source-input renaming, before predicting reserved ciphertext. No key was found,
so no renaming or reserve prediction exists. The first failed gate stops the
remaining stages.

## Recovery and resource results

Six small cases exhaust all initial keys: two positive and one no-double negative
at p5, and likewise at p7. All15480 candidate-key checks agree with the native
verdicts; each positive has one valid key and each negative has none.
Tiny fits complete in0.002..0.308 native seconds with one worker.

The first83-card source has709 shared-prefix states. Its saved pre-call formula
contains7579 assertions and24,770 AST nodes. Formula construction takes0.746s.
The Z3 QF_ABV call uses16threads, requests30seconds and max_memory4096, no hints
or retries. It returns:

| Quantity | Retained value |
|---|---:|
|Native verdict|UNKNOWN, reason `timeout`|
|Actual native interval|228.379s|
|Nominal timeout|30s|
|Decisions|108274|
|Conflicts|5213|
|Native Boolean variables created|43842493|
|Array axiom2 count|4576197|
|Z3-reported max-memory|27952.26|

Thus search did begin; pure presolve time is not separately measured. The solver
settings were not effective hard process limits. During the overrun an OS
snapshot observed about8.0GB working set; this is not an independent peak-memory
measurement. Do not interpret max_memory4096 as an enforced total-process cap.

A stop was prepared after checking the live worker, but the process completed
before the stop command found it. No process was killed; the producer exits0
with the native UNKNOWN receipt. The operational overrun is preserved, not
reported as a30-second result or an externally interrupted native verdict.
Future expensive runs require an external watchdog; this run was not restarted.

Source1 unknown-key fit, actual target fit and matched N770control fit are all
UNRUN. The source0 problem is independently known satisfiable, so UNKNOWN is
strictly a recovery failure, not a refutation of the rule or these parameters.

## Independent exact ground audit

The auditor regenerates both random keys/head assignments using prefix-history
lookup rather than producer trie construction. It replays all2054 synthetic
payload cells by physical inverse positions and independently checks the circle
updates at every node. Full source/input/key hashes and coverage agree.

For the saved source0 formula, it derives concrete position/successor/predecessor
arrays from the known key using ordinary physical swap-and-rotate replay. It
parses the saved SMT and evaluates every Boolean, bitvector, select/store and
array equality in a separate pure Python ground interpreter. **All7579 saved
assertions are true** under that complete known assignment. No SMT search or
source truth hint is supplied to the blind fitter by this diagnostic.

The producer queried its assertion count after native check and records6159;
the saved pre-call formula has7579. The audit initially compared those counts,
then corrected only that metadata expectation: the full saved formula is what
is grounded and validated. The original producer, formula and native result
remain unchanged. Native simplification details are not inferred from the count.
All brute-force-valid tiny keys also satisfy their saved formulas.
The independent auditor exits0 in about0.8seconds.

## Consequence

The adjacent-swap equivalence is a valid new representation, but this generic
array-SMT attempt has no demonstrated83-card recovery capability. Its apparent
compactness did not avoid a large native expansion. No unchanged longer SMT
retry is justified. A future attempt needs genuinely different inference or
identifying structure, rather than another solver budget for this encoding.
Naugam remains an open candidate family; full-corpus compatibility is unestablished.

All actual data were already exposed. Raw coordinates zero-based/header-inclusive,
half-open; payload time t corresponds to raw position t+1. All1036 actual cells
are loaded;817/210 counts explicitly refer to the retained1027 cells. Synthetic
payload fixtures never replace the analysis corpus. No statistical p-value,
language, key identity or cipher solution is claimed.

Corpus SHA256:
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
Saved source0 formula SHA256:
`71aadb6f61e27bb66ec373c9701088a9c993af7f14150c8b6a7d50a6f2987467`.
Source keys, inputs, programs/formulas and results are hash-bound in
result.json/audit.json. Audit without fitting:

```
uv.exe run --no-project --with z3-solver==5.4.1 python -B experiments/naugam_linked_circle/check.py
```

The frozen producer run.py overwrites artifacts if intentionally rerun. No
old-workspace executable dependency is used.
