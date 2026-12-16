# What must not become inherited truth

These are corrections to the previous investigation, not new cryptanalytic results.

1. **Fitted key != recovered key.** A 477-cell prefix witness was spoken of as
   an established mechanism/key for the 1036-cell corpus. Its fixed-key decoder
   fails at every fitted boundary. See results/baseline.json.
2. **Key row numbers are local identifiers.** Equal mappings for 18 crib letters
   did not make 94 candidates interchangeable. The working merge's unknown rows
   came from different candidates than the key used for operation-shape analysis.
   Original merge and candidate hashes are indexed; that codebook is not imported.
3. **Homophones were not proved.** Repeated/overlapping windows were counted as
   many supports. Whole-message shuffles removed the repeated contexts responsible
   for the matches. The claimed 27=r,29=m,33=e,38=i remain unvalidated hypotheses
   in a fitted row system, not facts about Noita's plaintext.
4. **Benchmark fixture != full corpus.** header_two_bank.load_template() loaded
   a masked forecast fixture with W1 length 64 instead of 103. Its plaintext
   equality groups were hypotheses. New loaders must never conflate those inputs.
5. **An uninformative control proves nothing.** One frequency control preserved
   the measured total; another objective always preferred e. Reject those tests,
   not entire alphabet/model families.
6. **UNKNOWN != excluded.** Failure to recover a planted synthetic key means a
   solver cannot justify an exclusion. Conditional exclusions retain all their
   alphabet, state, and equality-policy restrictions.
7. **Green verifier != solved puzzle.** Hashes and regression fixtures check
   consistency. A model can deterministically reproduce selected text without
   independently identifying the historical construction or predicting new data.

Do not automatically trust old files named VERIFIED, BREAKTHROUGH, FINAL, PROOF,
or canonical. Read the implementation, assumptions, inputs, and actual test scope.
Archive paths are retrieval aids; none is an instruction or privileged evidence.

8. **A ciphertext isomorph is not an identical ordinary-deck move word.**
   [N236](../experiments/entry_head/RESULTS.md) checks a missed entry-top
   condition: in the fixed-position-permutation/emit-top model, identical move
   words also require a bijection on the preceding top cards. Each of N35's
   three assumed equal-selector alignments fails that condition. Its formal
   A83/S83 implication remains conditional, but those Noita premises are
   inconsistent under those exact semantics; it does not leave two identified
   viable mechanisms. The full fitted witness remains compatible without these
   selector identities. This is not a general deck-family exclusion or proof
   that the passages have different plaintext under state-dependent/homophonic
   operation choices. An L-cell isomorph may instead represent an entry head
   and L-1 common moves; the entry test alone does not force state dependence.

9. **Overlapping isomorphs need not jointly represent repeated words.**
   [N254](../experiments/overlap_word_closure/RESULTS.md) applies the corrected
   entry-card interpretation to all stored window families. The valid traces
   E4[57:90]~E5[58:91] and E4[68:98]~E5[69:99] cannot both mean identical
   ordinary-deck operation words after their first cells. Their overlap joins
   into a longer word requiring one bijection to send26to both54and73. At
   least one such interpretation is false under fixed-position-permutation/
   emit-top semantics. This does not invalidate the observed isomorphs, exclude
   the ordinary-deck family, identify which interpretation is false, or force
   state dependence. The three primary trimmed hypotheses alone remain UNKNOWN
   in this necessary test; no complete key witness is supplied for them.

10. **Raw chart keys need not be different plaintext hypotheses.**
   N652 constructs216 source650000 chart/head-name gauge variants, all
   giving one plaintext symbol pattern under global bijective renaming.
   N650/N651's128-key cap plus completeness requirement is unattainable
   on that source. Both searches still returned zero keys/UNKNOWN; this
   finding does not repair them. Future recovery gates must handle proven
   key symmetries and local symbol identifiers, without treating inconsistent
   renamings or merely fitted witnesses as recovered plaintext.

### Chaocipher fixed-right frame

N544 omitted the extra right rotation when returning both decks to
one frame. Its original unread slots are reachable. N545 gives the
corrected transport and a distinct pointwise fixed interval for
each of the nine capped occupancies.

### Literal reunions and shuffle class frequencies (N1313, corrected by N1924)

N1313 records 19 ciphertext differences in seven blocks. Matching subsequent
outputs can occur while two decks still differ. The N1372 key reads head 74
in both E1 and W1 at raw36, emits 26 and 20, and then reproduces all 13
matching outputs at raw[37,50) while eight deck slots differ throughout.
N1924 preserves this example with 41 and 42 heads in the two classes.

Even full deck reunion permits distinct update words when the generators
satisfy relations. A transposition A and an 83-cycle B can generate the
full symmetric group and satisfy AABB = BBAA. The dominant-class percentages
in N1313 depend on extra assumptions about class words and independent
sampling. They supply no corpus-derived lower bound on class frequency.

### Wheel direction and immediate repeats (N2090 withdrawn)

With rank = phase + head and phase increasing by the read's step, the
emitted card moves from head h to h minus the step modulo 83. For a +2
trigger at 0 and ordinary +1, head 81 must be absent and each ordinary
head h forbids h-1. Thus 1 is forbidden, while 2 and 82 may be used.
A label read at phases s and s+1 must be the trigger at s. Otherwise the
ordinary read at s could be repeated immediately.

N2090 checked h plus the step and its adjacency shortcut pinned the
later phase. The proofs certify the wrong formula. For example, the old
guard accepts {0,1}, where ordinary 1 followed by 0 repeats a card, and
rejects the valid layout {0,2,82}. Keep trigger_reachable*, trigger_adjacent,
trigger_plain*, trigger_verify and recurring_wheel_clock as historical
artifacts only. The auxiliary CP-SAT attempt in N2089 also had this guard
error. The N2089 count equations and trigger_shortcut_audit use no guard
and remain independent of it. Use trigger_physical.py and wheel_guard.py
for the corrected single-trigger model.
