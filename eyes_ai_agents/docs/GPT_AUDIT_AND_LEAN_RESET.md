# GPT Usage Audit, Disk Cleanup, and Lean Research Reset (2026-11-27)

This note records an unvarnished audit of the prior 40 days of GPT/Codex work on
this repository (`2026-10-18` to `2026-11-27`), documents the cleanup of
regenerable disk bloat, and replaces the self-inflicted compliance loop with a
lean working standard.

**Status unchanged:** The Eyes cipher remains unsolved. No mechanism, key,
plaintext, or language is established.

---

## 1. 40-Day GPT Usage Audit (Exact Numbers)

Primary sources: Codex rollout `01a18c7f-fe8e-7262-a701-a1b74434a266`
(`2026-10-30` to `2026-11-27`), secondary thread `01a1a185` (`2026-11-03` to
`2026-11-15`), `state_5.sqlite`, `thread_history_1.sqlite`, `goals_1.sqlite`,
`ledger.csv`, and `experiments/`.

- **Scale:** **3,333,887,269** total tokens across API usage records
  (`3,301,451,578` in `state_5.sqlite`) in the main `/goal` thread + **2,774,900**
  in the secondary thread; **17.70M** output tokens (**8.38M** reasoning);
  **162.72 hours** active turn time (**10.60 hours** actual command execution;
  **93.5%** LLM generation/thinking/polling); **1,132** recorded turns (**47**
  human messages vs. **1,107** automated `/goal` nudges; **73** compactions);
  **12,685** `exec` calls.
- **Outcome:** **1,242** ledger rows (`B01`–`N1232`), **1,177** experiment
  directories, **464,746** lines of Python (`4,643` files), **51.52 GB** of
  files before cleanup — and **0 solved panels, 0 recovered keys, 0 decoded
  characters**.
- **Platform vs. self-inflicted guardrails:**
  - OpenAI/safety refusals: **0**.
  - Tool/sandbox access blocks: **4** (uv cache sandbox denial, Discord URL
    policy in Computer Use, two web/caption fetch failures).
  - Usage-limit failures: **68 of 68** failed turns (`6.0%` of turns), driven by
    burning 3.33B tokens mostly on churn.
- **Self-inflicted bureaucracy / plumbing overhead:**
  - **5,401 / 12,685 (`42.6%`)** `exec` calls were pure plumbing: `1,991`
    standalone independent audits, `1,759` ledger reads, `937` ledger/manifest
    updates, `408` protocol/doc edits, `150` `RESULTS.md` writes, `156`
    standalone `verify.py` calls (`1,187` total `verify.py` runs: `1,117` pass,
    `13` fail — `98.8%` redundant).
  - Proportional token cost of plumbing: **1,371.45M total tokens (`41.1%`)**
    and **8.32M output tokens (`47.0%`)**.
  - **499** standalone `audit*.py` scripts (**58,067 LOC**, `12.5%` of all
    experiment Python) and **1,010 / 1,242 (`81.3%`)** ledger rows independently
    re-auditing mostly negative or timed-out runs.
  - On `2026-11-16`, GPT corrupted `ledger.csv` during its own automated
    registration and spent **11.70M tokens** reconstructing exact byte history
    (`tmp/ledger_restore/`) to match `SHA256SUMS.txt`.
- **Arbitrary self-imposed blocks:**
  - **`actualUNRUN` gate theater:** **75** ledger entries recorded a synthetic
    `gate FAIL` and **48** explicitly left the actual Eyes ciphertext unrun
    after coding, auditing, documenting, and hashing the experiment.
  - **1-CPU handicap:** For 12 days on a 24-thread / 76 GB RAM machine,
    **83 / 95 (`87.4%`)** CP-SAT worker configs used `num_search_workers=1`
    until manually caught on `2026-11-11`; **26 / 109 (`23.9%`)** post-Nov-11
    configs still used `1` worker.
  - **Micro-timeouts ignoring user permission:** Despite explicit permission on
    `2026-10-30` and `2026-11-09` to run solvers for 10+ minutes when warranted,
    **111 / 134 (`82.8%`)** CP-SAT `max_time_in_seconds` settings were `<=60s`
    (`63` were `<=10s`), and **96 / 107 (`89.7%`)** after Nov 9 were still
    `<=60s` (`0` over `180s`), yielding **195 `UNRESOLVED`** ledger rows.
  - **Unilateral quit attempt (`2026-11-08`):** GPT marked the goal
    `blocked, not solved` after a local stall until pushed back by the user.
  - **Prohibition walls & unreadable ledger bloat:** **784 / 1,242 (`63.1%`)**
    `revisit_condition` cells contain prohibitions (`98` explicitly banning
    retries/tuning), and **1,012 / 1,242 (`81.5%`)** `scope` entries strip
    spaces to cram defensive disclaimers into a `1.20 MB` CSV.
- **Ignored strategic resets:**
  - After the `2026-11-05` "mechanical and dreary" reset
    (`docs/WORKING_DIRECTION.md`), GPT logged **1,021 more** audited/hashed
    entries, kept plumbing at `31%–60%` daily, and generated `194 / 195` total
    `UNRESOLVED` timeouts.
  - After the `2026-11-14` premise-separation reset
    (`docs/PREMISE_EVIDENCE_MAP.md`), GPT logged `396` more entries including
    `46` still imposing multi-word equality ties and `32` more `actualUNRUN`
    blocks.
  - After the `2026-11-24` R3 focus directive, GPT scattered across **80**
    micro-experiments (`N1153`–`N1232`) in 3 days.

---

## 2. Disk Cleanup Performed (`2026-11-27`)

Freed **49.10 GB** (**20,708 files**, `68` empty directories, `0` errors),
reducing `experiments/` + `tmp/` + `results/` from **51.52 GB to 2.42 GB**:

| Removed regenerable category | Freed | Files |
|---|---:|---:|
| Solver inputs (`.cnf`, `.smt2`, `.units`, `.sets`, `.pbtxt`, `.pb`, `.cubin`) | 16.78 GB | 1,264 |
| Large scratch arrays/binaries (`>= 1 MB` `.npy`, `.npz`, `.bin`, `.pt`) | 9.76 GB | 757 |
| SAT/UNSAT proof logs (`.drat`, `.lrat`, `.drup`, `.lrit`, `actual.proof/drat.txt`) | 9.21 GB | 420 |
| Embedded experiment virtualenvs (`header_rank_phase/.venv*`, `interview_audio/.venv`) | 4.83 GB | 16,631 |
| Giant raw JSON dumps (`>= 10 MB`, non-evidence) | 3.90 GB | 133 |
| Compressed proofs, CNFs, and `>= 10 MB` `.gz` dumps | 2.01 GB | 1,367 |
| Downloadable Whisper weights (`interview_audio/models/large-v3-turbo.pt`) | 1.62 GB | 1 |
| Large solver stdout/logs (`>= 1 MB`) | 0.95 GB | 51 |
| Compiled scratch binaries (`.dll`, `.exe`, `.pdb`, `.obj`, `.o`, `.lib`, `.pyc`) | 0.03 GB | 75 |
| Forensic ledger scratch (`tmp/ledger_restore/`) | <0.01 GB | 9 |
| **Total freed** | **49.10 GB** | **20,708** |

**Preserved intact:** all 26 baseline files in `SHA256SUMS.txt`, all 1,242
`ledger.csv` evidence targets, all `.py`/`.c`/`.cpp`/`.zig` scripts, all
`1,152` `RESULTS.md` summaries, small result JSONs, and media/audio sources.

---

## 3. Lean Working Rules (Effective Immediately)

Keep scientific rigor for claims; strip away compliance theater:

1. **Keep `ledger.csv` concise and readable.** Write normal spaced English
   (1–2 sentences for `scope` and `revisit_condition`). Log substantive tests,
   real exclusions, and positive leads — not disposable scratch probes.
2. **Audit proportionally.** Do **not** write a standalone `audit*.py` /
   `audit.json` for every negative, exploratory, or timed-out run. Reserve full
   independent replay/certification for candidate keys, decoded text, or broad
   family exclusions you actually rely on.
3. **No `actualUNRUN` theater.** Do a fast correctness check on a small synthetic
   instance (seconds), then run directly on `data/corpus.json`. Do not ship and
   log a full experiment that never touched the Eyes.
4. **Use the machine properly.** Default to `16` workers for parallel solvers on
   this 24-thread / 76 GB RAM workstation, log search progress, and allocate
   meaningful budgets (minutes, not 10-second caps) to serious attacks instead
   of spawning dozens of micro-capped timeouts.
5. **No disk hoarding.** Never keep `.cnf`, `.drat`/`.lrat`/`.drup`, `.smt2`,
   multi-MB `.npy`/`.npz` scratch tables, or per-experiment `.venv`s after a
   run finishes. Use `uv run --no-project --with ...` and delete intermediate
   solver dumps once summarized.
6. **No artificial self-bans.** Never unilaterally halt work or write blanket
   "do not retry/tune" rules in `ledger.csv`; record exact tested scope instead.

---

## 4. Concrete Next Solving Tracks

Grounded in the verified corpus observables (opening prefix tree, exact
same-offset literal re-syncs in `E1/W1` and `E4/E5`, indel-triggered relabeled
isomorphs in `E4/W4` and `W1/E2`, `lag 1 = 0`, flat `IC34 = 0.01165`) and the
clean recent closures (`N1208`/`N1209` closing 79,762 compact `K <= 37` R3
rules; `N1212`/`N1217` closing 1,309 `K <= 37` `OMIT_PREV` rules; `N1229`–`N1232`
closing simple shared fixed clocks with `<= 52` heads):

1. **Directly test wide-alphabet `OMIT_PREV` (`K = 42..82`) on the actual Eyes
   with language-guided search.** `N1211` showed wide `OMIT_PREV` (`K=63`,
   mixed-case/digits/punctuation) is the only screened reversible mechanism that
   simultaneously matches flat `IC34`, low short lags, exact `E1/W1[37:50)`
   re-syncs, full-valid isomorphs, and `E4/E5` indel breakage — yet `N1217` left
   all 30 wide Eyes solves unrun. Attack it with fast native/GPU language-scored
   search (English + Finnish + Noita vocabulary) rather than pure combinatorial
   SAT.
2. **Test simple developer-authorable 2-layer position/stream + outer S-box
   ciphers (with omit-previous).** A 15-line C++/Lua cipher of the form
   `c_t = S_omit(prev)[(p_t + k_t) mod 82]` (where `k_t` is a simple PRNG,
   running key, word-stepped key, or position function and `S` is a fixed
   83-symbol permutation) immediately explains literal same-offset re-syncs,
   universal `lag 1 = 0`, and non-arithmetic relabeled isomorphs on indels —
   without needing an 83-card physical deck.
3. **Prioritize non-character tokenization (BPE / digraph / syllable / word
   pieces) + simple stateful emission.** Only 16 of 1,242 ledger rows touched
   tokenization/BPE despite `83` output symbols being a natural compact token
   or syllable inventory and explaining flat character-level IC and short panel
   lengths (`99–137` symbols).
4. **Separate alignment premises strictly during attacks.** Anchor on zero-crib
   literal structure first (the 9-panel opening tree + `E1/W1` and `E4/E5`
   literal re-syncs) and hold `E4/W4` (`H3`) and `W1/E2` (`H5`) out as
   predictive validation checks rather than hard-coding all four legacy
   isomorphs together.
