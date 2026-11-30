# Minimal Constructive GAK Reproduction

Pure Python stdlib constructive GAK witness-search and alphabet-reduction pipeline:

1. **(Un)read-invariant trajectory router (`router.py`)**
   - Keeps every operation immediately reversible (`op[0] == p`).
   - Tracks each card's inverse path from its previous emission (`O(gap)`).
   - Marks traversed landings as *read* once a card is re-emitted; swaps only *unread* entries so already-decoded equalities remain invariant.
   - Routes constrained symbols via read-aware shortest paths over unread swaps, with optional bounded rollout lookahead (`lookahead_events`) and body/marker rules (`exclusive_markers`, `max_run`).

2. **Policy compiler & independent auditor (`policy.py`, `data.json`)**
   - Policy is my terms for "which set of isomorphs" to apply.
   - Uses a local implementation of the `eye-inspector` pattern generator and compiles `site15_e4c0`, `site18_e4c0`, `site18_e4c0_prefix_markers` (i.e. the 18 'main' isomorph patterns plus the post-marker matching CT prefixes = 146 equality groups), and `site18_e4c0_lit`.
   - Verifies full 1,036-card forward deck replay, equality groups.

3. **Alphabet reduction, conflict-directed backjumping & frontier resume (`reduction.py`)**
   - **`--mode cool`**: prefers reusing least-read operations to preserve routing flexibility.
   - **`--warm-start`**: initializes mutable operation rows from a larger key and reduces under a tighter `--alphabet` (optionally dropping a selector with `--drop-selector`).
   - **`--backjump`**: traces which prior event locked a blocking `(p, landing)` read entry on a failed card, taboos it at that event, and jumps back to its checkpoint.
   - **`resume`**: loads a partial frontier, rolls back `--rollback-events` steps, randomly shuffles `--resume-shuffle` unread entry pairs (preserving the decoded prefix), and continues searching.

## Quick start

Run the staged reduction campaign toward 36–37 symbols with live step-by-step progress (saves every improved `witness_aNN.json` and `best_frontier.json` into `fullrun_out/`).

```bash
python run_pipeline.py fullrun --target-alphabet 37 --seconds 6000
```

You can then continue directly from a previous run's best witness:

```bash
python run_pipeline.py fullrun --warm-start fullrun_out/best_witness.json --target-alphabet 36 --seconds 6000 --output-dir fullrun_out2
```

This will (likely) be able to reach solutions at the 36-37 level.

## Advanced

Construct followed by warm-reduce:

```bash
python run_pipeline.py construct --target site18_e4c0_prefix_markers --alphabet 82 --reserve 18 --exclusive-markers --max-run 3 --output-dir out/step1
python run_pipeline.py construct --target site18_e4c0_prefix_markers --alphabet 42 --warm-start out/step1/witness.json --reserve 12 --exclusive-markers --max-run 3 --save-frontier --output-dir out/step2
```

Resume a saved frontier with rollback and unread entry shuffle:

```bash
python run_pipeline.py resume --frontier out/step2/frontier.json --alphabet 41 --rollback-events 12 --resume-shuffle 16 --exclusive-markers --max-run 3 --output-dir out/step3
```
