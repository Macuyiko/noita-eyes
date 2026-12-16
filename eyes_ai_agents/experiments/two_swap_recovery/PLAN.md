# Joint two-swap key recovery

Freeze P4, fixed unique reads, one common hidden slot and one
optional disjoint transposition for each symbol. Common reset
sets initial card positions to card labels by slot renaming.
Solve for the hidden slot and the optional swap per physical
head. Track only emitted-card histories since their most recent
emission or reset. All transitions use a shared key. Check a
blind planted small key before actual data, and a repeated-card
negative. Exact returned keys must decode and re-encode.
Run 30 seconds of solver time for all nine raw [1:19) prefixes
and 45 seconds for full body, no cap on plaintext alphabet.
P4 and lag-two ties only where both positions are included.
Input exposed. Prefix fits may be replayed with the frozen key
on the remaining body as a diagnostic, not an unseen holdout.
Timeout means unknown. No statistical control or language score.
