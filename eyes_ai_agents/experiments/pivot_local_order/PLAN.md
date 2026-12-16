# N748: exact initial-order feasibility of short pair-output words

Model unchanged: N735 thirteen cards, two variable nonpivot read positions,
emit their unordered pair then0<-low<-high<-0; five static auxiliary symbols.
No input-alphabet cap or crib. Four common-input words remain hypotheses.

New inference: for a fixed short pair-output word, branch over its initial
pivot identity and each move's lower selected card. Track symbolic initial
positions through each cycle. Every orientation adds a strict inequality
between two initial positions. An acyclic inequality graph is necessary and
sufficient for some initial deck. This is local feasibility, not a common
full-panel history or actual key. It includes constraints beyond the old
common-card repeated-pair/star rule.

Discovery exposure: exploratory exhaustive four-card length5 words found
624 infeasible no-adjacent-double words not caught by that star rule. In
particular ab,ac,ad,bd,cd is impossible for four distinct cards. These are
post-discovery observations; not heldout predictions or statistical signals.

Falsifier: any mismatch with exhaustive physical initial-head enumeration,
any rejected known physical-source window, or a returned initial head that
fails literal replay. Frozen evaluation: all7776 five-output words over the
six pairs of four cards, plus64 deterministic random words on at most six
cards; independently enumerate initial head orders including one unused pivot
when available. Replay every feasible returned head. Then test all670 saved
N737source0 word-compatible geometric candidates, five-normal-output sliding
windows across all9panels; auxiliaries are removed only under this static
recipe and preserve raw positions. Compare against the full old star rule,
not just raw no-doubles. Two known full-source charts must pass.

No new fitting/selection/native solver. Budget300seconds; if not all records
finish, report partial coverage/UNKNOWN, never silently skip records. The
candidate set is exposed and selection-biased by the earlier lazy physical
search, not random charts or independent controls. Fractions are descriptive
pruning of that exact set, not actual key-space estimates or pvalues. Actual
chart unknown; do not fit actual data or exclude the family from this test.
Sole full1036 corpus retained/read, coordinates zero-based/header-inclusive/
half-open; normal-subsequence windows explicitly carry raw positions. Hash
source/candidate/corpus/plan/code. Record result and baseline verification.
