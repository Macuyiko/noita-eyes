# N668: slot arrays do not yet recover a source

Unsolved. Z3 5.4.1 QF_ABV returned UNKNOWN (reason: timeout), zero keys,
639.190 seconds total /638.819 native against600 nominal seconds.
No actual native fit was admitted. No mechanism exclusion or plaintext claim.

The model implements the same D33/S8/K41 physical deck and three trimmed
input-word hypotheses as N665--667, using persistent slot arrays rather than
per-card state histories. There are577 prefix edges,481 merged head variables
and1805 assertions. Widened unsigned modular indices avoid small-deck overflow.
Native statistics show25,838,783 decisions,476,588 conflicts and13 parallel
cubes. Sixteen threads were configured. Windows resource samples independently
show6,394 CPU-seconds over559 elapsed seconds at the final sample, about11.4
cores on average; working set was13.70 GB. This confirms parallel work, not
efficient scaling. Native peak-memory statistic is13,543.25 MB. Compared with
the earlier CP encoding, the representation is smaller; the fresh source and
different solver prevent a causal runtime comparison.

Fresh fixed source668000 has83 eyes overall and in training,41 training heads.
It uses the target's full prefix topology including reserve and copied-word
classes; neither topology nor target is pristine holdout. Generation uses direct
random/greedy head coloring, no optimizer, resampling, hints or coverage repair.
Training global panels0,1,2,6,7,8 contain667 retained cells; reserve3,4,5 contain360.
Raw0 is external; retained t equals raw t+1. Word entries remain untied; offsets
1..L-1 alone share inputs. Corpus is full1036 cells from data/corpus.json.

Independent standard-library audit exhaustively checks30,960 keys over12 tiny
cases, regenerates the source choices, verifies all1027 physical source cells
and exact prefix paths, and checks the admission/alignment gates. PASS. No key
means no input-name alignment or reserve prediction. The native model's known
source was not supplied as a hint. The source failure leaves arbitrary-deck
Naugam compatibility unresolved. Another unchanged seed/budget is not justified
by this result; revisit requires identifying structure or a separately justified
necessary-condition argument.

Input hashes (SHA256):

- Corpus:6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276
- Full source rows:653f49529226a727fc3574971c3d407af7b630f2f78e216b5ae99211c598718e
- Source input heads:f7cde6c75959c898146b6cebedc2eec4e1c861763b7f5c6f98c33bac69b7852a
- Source key:6d6caf9f95dfb1ec6c6dc0ed9df75bf59f5d82d8becfa090a496fbf5267125d4
- Native assertions:adfb3830029bac04084a2e65a5e280a1d7471e7258c8dc8a3f8807046fffbc2d
- Receipt:e27e879bf9fb2365adedf09c9bac1bf883b9664f366dec95dbf9060d0e601760
- Audit code:2d54f1bc448eaa2da423f6bb368972bfd93174fa2fcee3fe8a97c7c4343ec440

Receipt additionally pins source/preflight/control files, producer code, plan and
the frozen independent physics helper. Reproduce:

```text
uv run --no-project python -B experiments/naugam_slot_arrays/audit.py
```

## CP-SAT presolve diagnostic requested during the run

The current run is Z3. Saved earlier CP-SAT records show N666 has1,301,392
branches and318,576 conflicts; N667 has976,066 branches and182,207 conflicts.
Both used16 workers and entered search. These totals do not establish presolve
duration or time efficiency. Their phase logs were not retained. README now
requires future substantial CP-SAT runs to save log_search_progress output,
including search start, and to report phase timing separately. Historical
records remain unchanged.
