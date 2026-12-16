# Predicting input equality from transported next eyes

Freeze each state graph and its derived partial maps from
STATE_LOOPS_PLAN. At any linked state occurrence, transport
its next observed eye along all known state-graph paths.
At a second state occurrence, the transported eye equals
its own next observed eye exactly when the two next inputs
are the same. This follows from the global eye action and
unique decoding from a state. Record only pairs not already
tied, and retain one path per inference.

After the frozen evaluation, add forced equalities and
recompute the state graph until stable or 20 rounds, with
a 20000 lifted-state cap per source. Check that no new
equality conflicts with a forced inequality or exact word
isomorphism. Replay each positive inference and report
unknown if a cap is reached. Test both reset conventions,
both entry conventions and all gap policies. All outputs
were previously exposed; these are conditional plaintext
relations, not predictions of literal plaintext characters.
