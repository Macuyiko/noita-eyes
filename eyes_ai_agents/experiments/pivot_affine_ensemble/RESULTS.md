# Header-inclusive packed affine pivot model: no compatible chart

The completed native search reports no compatible chart among all6806
affine packed-pair charts for the actual Eyes under one common raw-message
starting deck. No plaintext equalities or language are assumed. This is
a conditional model exclusion, not a decryption or general pair/GAK/XGAK
exclusion. Large native infeasibilities are not independently proved here.

## Exact scope

An eye c decodes to v=(a*c+b)mod83, a1..82,b0..82. Values0..77 label
lexicographic unordered pairs of13 identities;78..82 are five static
auxiliary inputs. A pair input reads nonpivot positions i<j, emits their
identities and updates0<-i,i<-j,j<-0. All66 heads and5 auxiliary inputs
are allowed; auxiliary steps leave cards unchanged. Every panel starts
from the same unknown initial deck. Raw position0 is treated as output,
not an external IV or per-panel initialization instruction.

Colexicographic packing and the opposite fixed three-cycle orientation
are included through the independently checked N647 equivalences. This
does not cover arbitrary keyed charts, input-dependent cycle directions,
card-changing auxiliary steps, header-dependent resets, or raw offsets1/2.
The header-inclusive scope was chosen from previous calibration cost,
before target fitting, not to select a favorable target result.

All1036 corpus symbols are retained and historically exposed. Training
E1,W1,E2,E4,W4,E5 has673 raw cells, reserve W2,E3,W3 has363. Exact
prechecks and native fitting use training only. The short check takes
first40 pair events per train panel after removing that chart's auxiliary
symbols. Failure of this necessary prefix excludes a full-history fit;
no silent replacement/truncation of the corpus is used. Positions are
zero-based/header-inclusive, intervals half-open. No PT ties or crib is used.

## Coverage and budget

| Final chart outcome | Count |
|---|---:|
|Pair-repeat raw certificate|108|
|Shared pair-prefix fork certificate|9|
|Native necessary-prefix INFEASIBLE|6684|
|Native full-training INFEASIBLE|5|
|Unresolved or compatible charts|0|

The original600-wall-second target batch stopped at600.08 seconds with
930 unstarted charts and one unstarted full-training stage. It remains
recorded as incomplete in target.json. A separate FINISH_PLAN.md was
registered after4900 target native rejections, before extra work. It
permitted only unstarted chart/stages, without retrying rejections or
attempted full enumerations, with a separate600-second ceiling. That batch
processed exactly931 eligible cases in121.65 seconds. All older records
remain unchanged; target_finished.json records the combined coverage.

Native per-case limits remain prefix5 seconds and full projected
enumeration60 wall seconds/128 keys, pinned ORTools9.15.6755, one worker,
seed646. No extra charts, cap-tuned fits or native UNKNOWN exclusions are
used. No actual training key survives, so no actual reserve key filtering
or plaintext/selector decoding is reached. The completed negative result
uses673 train cells or explicit necessary subsets of them.

## Recovery checks

Fresh affine source649000 passed the identical header-inclusive pipeline:
all6806 charts processed, one correct chart/initial deck remains, and all
1036 source input codes decode exactly. Its scan took17.93 seconds. Its
two adjacent doubles of one auxiliary eye make preliminary chart inference
easier than on the actual no-adjacent-double corpus; it is not treated as
a representative statistical null or proof of equal search difficulty.

A supplementary no-adjacent-double source649001 was prospectively
registered in MATCHED_CONTROL_PLAN.md during the target run after1500
native rejections. It rejects only consecutive identical auxiliary input
codes during generation; pair steps already forbid adjacent pair doubles.
It uses unchanged family/order/per-case and600-wall budgets and starts
after target execution to avoid resource competition. This post-admission
check does not rewrite the original admission gate. It completes all6806
charts in557.12 seconds:1910 pair-repeat and4 fork certificates,4891
native prefix rejections, and one complete chart/initial-key survivor.
That survivor is the generating chart/key and exactly decodes all1036
source inputs. Its ciphertext has zero adjacent doubles. No completion
batch or modified fitting budget is needed for this control.

## Independent verification and limits

The independent audit imports no producer/search framework. Across the
three completed datasets it checks20418 dataset/chart configurations,
8589 raw certificates and11829 distinct native input bindings; the earlier
incomplete target records are also checked but not counted as independent
replications. It physically regenerates2072 source cells through inverse-
position updates and replays both positive keys and all frozen training/
reserve decodes. It also checks
the completion request and that every older ineligible record is unchanged.
Large native UNSAT/enumeration completeness is solver-reported, not an
independent proof certificate. The prior N646/N648 small exact physical
oracles and source recovery checks remain separate supporting calibration.

No statistical significance, historical mechanism, key, plaintext or
language is claimed. This rules out only the stated simple numerical
charts with common header-inclusive reset; the broader puzzle is unsolved.

Commands:

```text
uv.exe run --no-project --with ortools==9.15.6755 python -B experiments/pivot_affine_ensemble/run.py
uv.exe run --no-project --with ortools==9.15.6755 python -B experiments/pivot_affine_ensemble/finish.py target
uv.exe run --no-project --with ortools==9.15.6755 python -B experiments/pivot_affine_ensemble/matched.py
uv.exe run --no-project python -B experiments/pivot_affine_ensemble/audit.py
```

Exact corpus, source/input/key, producer/dependency and plan hashes are
recorded in result.json, source.json, matched_result.json and the completion
request/result receipts. The final independent audit summary is audit.json.
No actual key exists to hash. Original result receipt SHA256:
5108a76e634418a39de42e542faf477835a02f1c5da6e7d5e878616589187904.
Target-completion result receipt SHA256:
45185da4cef99ac7aa2b43e93794ea4841a45c3ee4ac267be91c76b92f31e7b0.
Matched-control result receipt SHA256:
973058f6e7ea0d509e125f2748126d9094f0073331aa616a806a5ce21413fbed.
Independent audit SHA256:
c4d75528ce1c88cd7f6c9b121e10d0d6b8bb3b6ce9a8ea538ce8b35b32d62907.
