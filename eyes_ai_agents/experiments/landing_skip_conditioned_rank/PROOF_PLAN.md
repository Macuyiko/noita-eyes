# Check the archived H1-only proof without a solver rerun

Verify the saved cap-ten CNF using the exact audited mode
clauses, all prior H1-only certificates, the three new units
and the independently reconstructed counter. Check the saved
DRAT proof with drat-trim in plain RUP-only mode, ignoring
deletions and requiring a final verified empty clause. Ignoring
deletions is safe for RUP because earlier clauses remain
available. Use a 180-second verifier-only guard. Keep the
original timed-out proof log. A timeout leaves the exclusion
uncertified. Do not change any solver input or proof bytes.
