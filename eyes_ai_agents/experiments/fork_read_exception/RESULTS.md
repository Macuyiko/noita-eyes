# One altered read at the seven-cell boundary does not repair the right word

**Giving W4[74] and E5[72] different nonzero heads still produces no
joint key.** The cipher model is unchanged: emit from one of 37 slots,
rotate the deck by 37 on a nonzero read, do the 83-slot Mongean shuffle
on zero. Common reset at raw 1, two private bridges from raw 21, identical
33 left heads at W4[34:67)/E5[33:66), one inserted W4[67]. On the right
the ordinary exception changes the emitted card but not the update. All
other W4[68:101)/E5[66:99) heads have to match. A previously exposed
ciphertext isomorph does not by itself impose any of these head ties.

The full 8,192 by 4,096 private-tape grid was available, not just the
tapes left over from the all-equal model. Individual-arm filters leave
3,699 by 1,949 on Eyes. Every one of the 7,209,351 remaining products
was processed with zero caps. The two repairs planted in controls were
physically recovered and replayed with exceptional W/E heads 4/2 and
6/14. A global label renaming had the same negative counts. This is a
native computational exclusion within the stated model, not a plaintext
claim or a formally proof-logged SAT result.

## Two disjoint right-hand intervals

As a separate relaxation, **erase W4[68:75) completely** and require only
the 26 late W4 right observations, still with the whole E5 continuation
and a constant right partner map. Even that is impossible. The full grid
again had 7,209,351 products after the arm filters; no caps. An independent
17/16 split implementation, starting from the N1182 left-only frontier,
rejected **82,084/82,084**, with neither unfinished nor skipped target cases.
Both implementations retained the repair plants on the masked test.

N1187 had already proved the complementary result: the **first seven**
W4 right observations cannot jointly match, even if the last 26 W4
outputs are not supplied. These intervals are disjoint obligations on
one model, not independent statistical replications. With the left ties
intact and a common right **update schedule**, any physical fit must
therefore use at least one unequal head in W4[68:75) *and* at least one
in W4[75:101). Masking an unequal ordinary read is legitimate in this
argument because both ordinary heads induce exactly the same rotation.
This is not an existence claim for a two-substitution repair.

All 1,036 symbols were loaded from `data/corpus.json`; positions are
zero-based, header-inclusive and half-open. Nothing after these W4/E5
windows was used for selection. Run `run.py`, `late_audit.py` and (after
the switch follow-up) `check.py` with `uv run --no-project python -B`.
`result.json` and `late_check.json` bind the full scopes, code, inputs,
statuses and control keys. See `PLAN.md` and `LATE_AUDIT_PLAN.md`.
