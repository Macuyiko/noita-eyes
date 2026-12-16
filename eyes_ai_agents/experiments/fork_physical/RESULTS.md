# W4/E5 common-reset physical junction test

The experiment has two distinct outcomes. **The first W4 partner is exactly
as ambiguous after enforcing the common raw-1 opening as it was with
independent entries: 81 of 83 labels are physically possible.** For the
*whole observed 33-cell W4 right word*, no fitting Eyes key was found, but
3,275 private histories are not decided. Both full joint planted words were
recovered under the same search budgets, with physical witnesses. This
does not certify that the real word is impossible.

* [Physical fork census](FORK_RESULTS.md): all 82,084 input tapes classified
  for the full shared left word; 63,668 fit with one fork deck; 42,160 also
  fit the inserted W4 cell and E5 right covariate.
* [Common opening forecast](OPENING_RESULTS.md): reconstruct raw 1, freeze
  witnesses, then score W4[68]. The actual 8 is just one of 81 choices.
* **Joint follow-up (uses W4 right observations in fitting).** Requiring the
  observed first four W4 labels together (8,32,26,63) has a complete common
  raw-1 witness. Its frozen continuation gives 68 at raw 72, not the actual
  5; later cells were not used to pick this witness. Revealing 12 and then
  all 33 cells is a retrospective joint model test, not blind forecasting.

For the joint test, track each label's two slot positions through the
shared reads and the single private W4 insertion. Both streams must read
one common head on aligned ticks. If both capture the tracked label, both
positions must equal that head. If neither captures it, the head must
avoid each observed noncapture. Reverse these allowed moves from the end
and restrict each label's initial slots through both private frames. Late
partner equations couple orbit starts, not just the two labels' individual
domains. Final disjoint chart packing is followed by actual encryption.

A second lookahead also tracks *different* W4/E5 labels that will meet in
the known right word, including intermediate checkpoints in the **left**
word. This lets a future shared read reject some earlier slot placements.
On the full reveal the first deep pass left 3,621 capped private histories;
the additional projection resolved 346 negatively. The remaining **3,275**
all hit the 65,536-node cap, none was skipped on wall time, and no full
target witness was returned. The same final IDs remained under global
relabeling. These are native search decisions (not independently proof-
logged UNSATs). Positive keys have independent literal replays. Sampled
card-pair projections and actual control slot positions were checked
independently, not every node of the negative branching search.

`open_joint_masks.u32.gz` saves that exact last frontier, not 3,275
possible plaintexts. Decompress to little-endian uint32: upper bits = W4
private flags at raw 21..33, low twelve bits = E5 flags at raw 21..32,
least significant bit first within each field. `frontier.py` regenerates
it from all archived status files and verifies the renamed list is equal.
Uncompressed SHA-256:
`3ad5e50cf5a91b048cf84b3240db7b37c13f1beb9e97a427ec3cd2bb89ddaa0f`.

**Scope.** One shared arbitrary deck at raw 1; raw 0 external; read heads
0..36, rotate by 37 ordinarily and Mongean on zero. Identical head words
on W4[34:67) ~ E5[33:66) and W4[68:101) ~ E5[66:99); W4[67] inserted.
No E4 path or later panel suffix required. These head identities and the
cipher are hypotheses. All target material previously exposed. Input
`data/corpus.json` (all 1036 loaded); raw, zero-based, half-open positions.
No established language, key, or decryption. A failure of this conjunction
would not establish a different cipher or show the passages have different
plaintext. Independent-label prediction should not be pursued at this
same scope: its support is already exactly known.

**Reproduce:** from this folder, `uv run --no-project python -B` with
`run.py`, `opening.py`, `partners.py`, `check.py`, `joint.py`, `look.py`,
`check_projection.py`, `check_look.py`, `check_joint.py`, `frontier.py`
in that order. Construction and caps in the separate pre-run plans.
Positive joint queries stop on a first witness, so a parallel rerun's
partially visited frontier can differ. The kept files are bound to the
archived execution, not a unique key. `audit.json` and `joint_audit.json`
pin the output records and checking programs.
