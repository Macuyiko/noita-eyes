# N360: named obstacle reproduced; its word-swap interpretation remains a hypothesis

The [original obstacle page](https://github.com/Lymm37/eye-messages/wiki/The-Funny%E2%80%90looking-Obstacle)
describes alternating unequal/equal E1/W1 runs of lengths4/4/4/13. Comparing
only the99aligned raw cells reproduces that profile exactly ONCE:

| Canonical raw interval in E1/W1 | Ciphertext relation |
|---|---|
| [1:25) | identical preceding24outputs |
| [25:29) | all four aligned outputs differ |
| [29:33) | four identical outputs |
| [33:37) | all four aligned outputs differ |
| [37:50) | thirteen identical outputs |

The two unequal blocks each consist of four distinct values on both sides.
Each therefore has the same local equality pattern0123and passes the necessary
isomorphism test for identical fixed-code inputs under arbitrary deck states.
Their one-cell entering extensions also pass (01234). These local passes are
only partial-label-bijection compatibility, not proof of identical plaintext
or a shared finite key.

The source suggests exchanged short plaintext fragments and discusses a
contextual conflict in the first unequal block. The actual output profile is
confirmed; the word-swap interpretation and localization of a plaintext change
are not promoted to facts here. The author's demonstrated key/example is not
supplied on this page, and no additional page or implementation was fetched.

The already recorded N335contextual certificate clarifies the distinction:

    E1[7]=29, E1[25]=80; W1[7]=29, W1[25]=29.

Under the ordinary entering-top model, if every chosen input in raw[8:26)
were identical between the two messages, the relative bijection would need
to map both29and80to29. Therefore some input differs in that whole interval.
Locating that difference specifically inside raw[25:29) additionally requires
a premise about the preceding input sequence. The literal ciphertext copy
raw[1:25)does not by itself prove that premise under arbitrary hidden states.
This does not refute the source's conditional interpretation or the possibility
of a swap; it records what is and is not established locally.

The profile is not new independent ciphertext evidence. N306already examined
raw[33:50)as a conditional isomorph, and N335/N353/N357already use E1/W1
constraints. This pass attaches the source's feature name to exact canonical
coordinates and prevents the descriptive name from becoming a plaintext crib.

The [Caboose page](https://github.com/Lymm37/eye-messages/wiki/The-Caboose)
describes a two-cell addition near repeated patterns in W1/E2 and lists several
possible linguistic interpretations. It supplies no literal numeric snippet,
diagram or exact coordinate convention on the viewed page. We therefore record
its definition without claiming an independent corpus reproduction or fixing
the positions/meaning of an insertion. No fresh all-window isomorph search or
automatic source-text constraint was introduced.

The two displayed edit dates are Nov9,2025(Caboose)andDec4,2025(Obstacle).
This was exactly two primary-page requests, no image assets, third-page
traversal, generic queries, authentication, source execution, posting or
developer-provenance hunt. The cached tool response is rendered text, not raw
HTTP or authenticated revision bytes. Source interpretations are attributed,
not adopted as established mechanics.

Before corpus reproduction, REPRODUCTION_PLAN.md froze this exact4/4/4/13
profile, the99aligned comparisons, and the two unequal blocks/one-cell
extensions. No length, offset, pair, metric or suffix variants were added.
The independent checker uses equality-change boundaries rather than groupby,
checks complete profile-match coverage and all pairwise pattern identities,
binds source/corpus/code/plans, and rechecks the old context certificate. PASS.
No calibration or statistical null is relevant to this direct descriptive
comparison; matching windows are not independent replications.

The full sole1036-cell corpus is retained unchanged. W1's four cells beyond
the99aligned E1cells are explicitly unpaired, not silently removed from the
corpus. All source and target data are preexposed, and every position here is
zero-based, header-inclusive, half-open. No key fitting, language claim,
plaintext discovery, blind holdout, forecast or puzzle solution is asserted.

Result SHA256:
6f8c3c43a7425026547583d9a0c2e48f7b617a063e72d06b0a70b6c1679f565c.
Checker SHA256:
27d7f3a4fd32f3adc7f2871585563525d7485c024a0adc8b92e00a39a6171698.
Exact source response, corpus/code/plan hashes, full equality runs, local
value/pattern comparisons and old-certificate binding are retained.

Commands:

    uv run --no-project python -X utf8 -B experiments/specific_feature_definitions/run.py
    uv run --no-project python -X utf8 -B experiments/specific_feature_definitions/check.py
    uv run --no-project python -X utf8 -B verify.py
