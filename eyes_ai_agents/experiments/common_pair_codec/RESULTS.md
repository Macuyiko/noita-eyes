# A common-letter-pair codec gives no coherent decode

One raw symbol was interpreted as one of83 fixed tokens:26 single letters and
57 common English bigrams selected from the pinned training resource. This
avoids N58's forced inventory of rare doubled letters. Greedy longest-match
encoding can represent any English letter string. The dictionary and one
raw->token permutation are hypotheses, not established Eyes properties.

All four fixed fits completed: actual, one context/copy-preserving Euler
control, and two disjoint ordinary-English synthetic passages with fresh keys.
Each received eight500000-swap restarts and at most50 cleanup sweeps. No
dictionary, alphabet, first-cell treatment or search budget was changed.

The actual nine expanded strings are incoherent. They contain local word-like
fragments, also present in the control output. The selected actual training
score is-1472.5374 over670 trigrams, reserve-1049.4762 over330. Control scores
are-1490.8826 and-1082.4867 respectively. These small score advantages do not
establish meaning, significance or a recovered key; all selected full outputs
are preserved in summary.json and jobs/*.result.json.

Synthetic recovery was uneven: plant0 recovers193/348 reserved token IDs
(55.46percent), plant1 recovers345/348 (99.14percent). Recovery was explicitly
diagnostic, not an admission gate, and all four fits were predeclared to run.
The failed plant prevents treating incoherence as a cipher/codec exclusion.
Both plants use the same book resource and fixed codec, so even the successful
case would be limited calibration rather than general key identifiability.

The independent checker rebuilds normalization, the57-pair inventory, greedy
encoding, all571787 token-language weights, and both encrypted plants. It
checks all32 saved keys/scores, training-only restart selection, every complete
expanded output, exact split counts, source/code/table/job/freeze hashes and
reserved token accuracies. It verifies control counts/bigrams/repeated4grams.
It does not replay every rejected proposal or prove global optimality. The
64 pre-fit swap-delta fixtures checked the score definition, not every native
C# trajectory. No exact p-value applies to one Euler control.

All1036 corpus values are retained, including first cells. Raw positions are
zero-based/header-inclusive/half-open, with688 prefix and348 reserved symbols;
letter positions after expansion are a separate coordinate system. All target
data were previously exposed. No language, plaintext, historical key or
mechanism was recovered. Park this fixed dictionary attempt without adding
special tokens, spaces, cribs or extra restarts to rescue fragments.

Reproduce source/result audit:
uv.exe run --no-project python -B experiments/common_pair_codec/check.py.
The four child PowerShell jobs and parent are terminal exit0. Receipts:
inputs.json, freeze.json, summary.json, audit.json and jobs/.
