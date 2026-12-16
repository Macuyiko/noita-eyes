# A validated direct root-to-head channel, not yet a recovery result

N882 turns N878's origin-basin argument into an explicit cyclic carrier
recurrence that can link early read heads directly to unknown root labels.
It is a new proposed encoding channel from the existing argument, not an
independent ciphertext signal or a new cipher identification.

For seen root labels T, set carrier[q]=root[q] when unseen, and
carrier[q]=carrier[q+D] otherwise. With unit D and an unseen anchor, these
equations have a unique solution. Before a message's first ciphertext
repeat, each observed fresh target c requires carrier[h-tS]=c. Full proof
and precise boundaries are in THEOREM.md. This can bridge multiple swaps
without assuming equal plaintext or pinning any key or head.

Validation, with independent physical and stationary representations:

- All605932 fresh-head checks at n3..7, every unit D, every S, every
  distinct-output prefix through n-1, and every next fresh head pass.
  Identity root covers arbitrary roots by card-label renaming, as justified
  in the proof. These are finite checks supporting the general proof.
- All44 anchored n3/n4 systems agree with complete carrier-assignment
  enumeration,8624 assignments including unanchored boundary systems.
  Independent first-exit construction also checks all smaller-mask cases
  through n7. Fully seen cycles have n solutions, so are not used.
- Actual full1036 yields112 symbolic target queries. Per-panel first-repeat
  raw positions are12,12,12,16,12,18,10,10,10. No actual root or head is
  supplied or inferred. These overlapping queries are not independent
  statistical observations.
- The exposed full N880 control yields114 queries; all pass against its
  known root and full physical trace. This is semantic calibration, not
  recovery of an unknown key. Entire trace is independently replayed.
- Boundary counterexample: n3,D1,S0,identity root, inputs[0,1,1] emits
  [0,0,2]. The old0 is repeated before fresh2, and the channel then fails.
  A separate example verifies membership is weaker than exact position.

Producer0.583s, independent audit0.308s; separate180s subprocess guards
enforced, no timeout/partial outcome. No native SAT or actual fit was run.
Exact source key/input/corpus/control/code/target hashes in result/audit.
Coordinates zero-based/header-inclusive/half-open. All inputs exposed;
no held-out prediction, likelihood, recovered key/plaintext/language,
actual-model compatibility/exclusion, or puzzle solution.

Implementation correction before registration: initial recursion omitted
the final case with n-1 previously seen labels. Both implementations were
corrected to include the frozen plan's full range; initial code/results/audit
remain in initial/. Corrected counts605932 replace initial382984. No theorem,
target selection or actual/control extraction changed. This was a missing
boundary check, not evidence overturning the rule.

Next concrete step: append redundant carrier equations to the validated
physical SAT encoding, preserve every old clause and model, compare complete
tiny key sets and full planted valuations, then measure planted recovery.
There is no acceleration claim until that gate passes. The channel stops
before the first repeat; it does not extend to the whole message merely
because a later target is locally fresh. No arbitrary-fixed-point treatment
of unanchored components, D0 or nonunit D.

Commands:

```
uv.exe run --no-project python -B experiments/naugam_root_carrier/run.py
uv.exe run --no-project python -B experiments/naugam_root_carrier/check.py
```
