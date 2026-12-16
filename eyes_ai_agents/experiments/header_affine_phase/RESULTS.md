# N168: numeric header-affine clock family excluded within exact scope

All 83 coefficients contradict the actual body prefix under this model:

    q(c_m[b]) = p_m[b] + b + k*(h_m-h_0) mod83

Here q is an arbitrary shared permutation of the canonical 83 raw labels,
the carriers p belong to one arbitrary shared set S of at most 37 codes,
h_m is the literal numeric first trigram, and b=fullpos-1. The first cell
is external to the body cipher in this hypothesis. All nonzero common linear
body slopes and affine numeric header coefficients reduce to this normalized
family by rescaling q/S and absorbing the common offset. This argument requires
arbitrary q/S; it does not preserve a separately specified numeric/contiguous S.
The zero body slope cannot produce all 83 observed body-prefix labels from
at most37 carriers per panel, since a fixed panel phase is a bijective shift.

Coefficient0 reuses N167's actual proof, independently rechecked here under its
original 60million-test/750000-state/90second limits:195876 complete closed nodes.
All 82 nonzero coefficients were searched once each on actual, header-fixed
global relabelling, and one matched per-panel control. All246 are complete
UNSAT certificates, with no UNKNOWN/unrun cases. Closed nodes: actual
9382, global9454, matched9682; total28518.
All248 native case times sum to 1.0053867s,
including the two positives. These timings exclude preparation, serialization,
and independent checking; they are receipts, not comparative benchmarks.

Budgets were frozen:20million union tests/250000states/60seconds per case,
10million completed nonzero proof-node safety checked between whole coefficient
triplets. No limit fired. Search logic differs from N166 only in occurrence
clock offsets; the checker verifies that source relationship literally.

The independent checker imports neither producer nor search. It rebuilds
literal occurrence sets directly from full coordinates, all rank pattern sets,
root gauge/anchor, every admissible branch and empty domain, child transitions,
memo state references, and complete root reachability. It also checks source,
input, producer and artifact hashes. Three damaged actual artifacts (phase,
pattern and branch) are rejected. Native test/state counts are bound receipts,
not independent re-execution of every rejected search operation.

Before the actual sweep,33 offset-aware n5 fixtures were compared with all120
permutations each:3960 exhaustive assignments, including a nontrivial injectivity
obstruction. The checker repeats these oracles and their proof checks. Fresh
compatibility positives at supplied k7/K26 and k31/K37 are both SAT. The former
returns a different prefix-compatible key with335/348 suffix codes supported;
the latter returns its generated q/S with348/348. These are compatibility
checks at supplied coefficients, not blind coefficient recovery or uniqueness.
Independent physical rotating-wheel reconstruction checks2054 source body cells.

Both controls fix all nine numeric header values. A global raw bijection is
therefore exact model invariance, not an independent negative or a p-value.
The matched control changes181 cells using per-panel bijections within equal
both-split count classes, fixes the N15 context glyphs and all header labels,
and preserves full/body prefix and suffix per-label histograms, within-panel
equality patterns, pinned contexts, and no doubles. It is not globally one
bijection. All nonzero coefficient budgets are identical across the three
datasets. Coefficient0 for the new matched control was NOT searched or claimed;
only the actual zero certificate is reused here.

All1036 actual symbols were loaded from data/corpus.json unchanged. Search
uses full[1:floor(2*n/3))679 cells; entire model body1027 cells; original348
suffix cells never enter search. Coordinates are zero-based/header-inclusive/
half-open, with the internal body-time conversion explicitly named. All actual
data were previously exposed; this is no untouched historical holdout. There
were no actual SAT witnesses to select or evaluate on the suffix.

The initial native tool output was truncated and its execution handle was lost.
The saved terminal report, all248 artifacts and absence of a live search process
were checked before auditing. No native case was restarted. One first checker
run mistakenly listed coefficient0 for both new controls; this unsupported
reporting extension was removed, then the complete checker was rerun. Native
inputs, results, search logic and budgets were unchanged.

This excludes only the stated canonical numeric header-affine clock family
with shared arbitrary q and <=37 carriers. It establishes neither a header's
function nor an encryption family. Nonlinear header maps, phases depending on
q(header), arbitrary independent phases, variable clocks, larger carrier sets,
and other encodings remain outside. Rejection of the matched control supplies
no special statistical evidence about the target. No language, meaningful
plaintext, historical key, authoring algorithm or solution has been recovered.

| Artifact | SHA256 |
|---|---|
| PROTOCOL.md | a3c57f011f35fead614ac68bcc37bb2d2c308daf708a7ede2bcaf73284484ba2 |
| prepare.py | 1b47edb83f8f342f1fd5f59e6685b1e0b839024c49420060daebcc6658ed4703 |
| search.py | 0f598bca5ce79e70f4a791c40ec81f6a8f21e7effff20bd61bc7e1158d3ec9ec |
| inputs.json | b67f6ae637cc9f5aaa4fe2c0eef915ae9aa3223c94d28022c3d6290b5414ff44 |
| run.py | b9c222f97afc009d120fb62e598325fa610491d382db186d616e963b254d0f9c |
| report.json | e2c907e72a802560b631261838445f9373223f80a49a5fa97c4e7e55cad9a696 |
| preflight.json | 9fe867e533672fe86deb7b5d5febc3d54fa496e3148594adf8397f7f4969fcf0 |
| check.py | 754f1a644d24365d2a23fd9f19cb00fcff7df61c7ff308cf505114afac588ca6 |
| audit.json | 5e0293c7a863fbe4c4c524252612719aa38dda0dfc43cf63bb1216b89a1ec14d |
| data/corpus.json | 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276 |
