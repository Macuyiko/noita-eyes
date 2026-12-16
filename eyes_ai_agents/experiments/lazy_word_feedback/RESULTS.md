# Lazy regex formulation fails the supplied-key runtime gate

No unknown-key diagnostic, Eyes or control fits ran. With the complete true
83-card key and37increments supplied, Z3 returned UNKNOWN/timeout on the679cell
positive prefix after10.257539seconds (requested10seconds). Thus this formulation
did not even pass the fixed-key mechanics runtime gate. No key recovery,
plaintext, cipher/language exclusion or improved resource performance follows.

The process exited normally with code0, was reaped, and used sampled private
commit1460510720bytes; no parent memory or wall watchdog fired. Total process
time12.438331seconds. Model text7983878bytes. Sampling does not establish exact
peak memory. Unlike N343's resource-terminated unknown-key jobs, this was a
supplied-key job; their memory/timing figures are not comparable benchmarks.

This was a new representation, not a larger budget or smaller vocabulary.
N343's exact7885word vocabulary,5852state DAG, visible-IV feedback law,
37distinct nonzero increments, q83permutation, word-boundary assumptions and
679prefix cells were preserved. Full residual word and prefix regex DAGs form
(word + space)* prefix(word). Strings are tied to shared directed-edge character
variables and modular increment equations. No symbolic-string regex literals,
cribs or language-score pruning were used.

The [official guide](https://microsoft.github.io/z3guide/docs/theories/Regular%20Expressions/)
motivated lazy symbolic-derivative unfolding and warns about incompleteness with
combined string constraints. It does not establish that this model would be
efficient. Installed Z3 version4.15.3 was used. Tiny5/7 prime fixed-key cases
on all240strings length1..4 over 'ab ' agree with direct word recognition.
That success does not generalize to full-size inference.

A fresh diagnostic key seed344001 used the same previously exposed word-aligned
source-offset rule asN343; this is not an independent source/vocabulary test.
The unchanged original time and memory probes passed using N343's corrected
direct-interpreter wrapper. No API errors, corrections, retries, changed
deadlines, alternative regex/string encodings or actual fits followed the failed
full-size gate. The true key still directly replays all1027body cells; timeout
does not contradict that known witness or prove UNSAT.

The independent checker verifies all11704full/prefix regex node definitions
against the stored transitions, reconstructs the complete finite word language
by set-valued induction, regenerates source/key/IV/ciphertext and supplied-key
decoding, checks all240tiny acceptance records, full-size jobs, hashes and
PID-matched normal terminal receipts. PASS. It does not replay native search
or produce a full-size native SAT result. No invalid original test was rewritten.

Full sole target corpus1036cells is loaded for shape, never replaced. This
preflight uses a named synthetic fixture; all actual cipher cells were unused
in inference. Intended body1027/prefix679/reserve348. Rawzero-based,
header-inclusive, half-open coordinates; all target/source data preexposed.

Preflight SHA-256:
c75b9b69436da9021884efc44fd675476d918866d73b8678091c267e488dcd06

Checker SHA-256:
53a276e1fa87c62309b2a725bfde1099efa1bd9976fec5abaad0dcbd067676f2

Exact input/code/plan/key/formula/receipt hashes: truth.json, preflight.json,
fixed.freeze.json and check.json. Recheck:

    uv run --no-project --with z3-solver==4.15.3.0 python -X utf8 -B experiments/lazy_word_feedback/check.py

This formulation is parked, with no automatic timeout/encoding/solver variants.
The Eyes remain unsolved.
