# Arbitrary-chart projective moving-blank obstruction

Model: 83 labeled tiles plus one blank, same initial board layout for panels;
frames act by fractional-linear maps on positions; equal inputs right-compose
the same frame update. Emit at new blank and swap old/new blanks. Allow
arbitrary initial tile coordinates and different initial frames. Treating H3
E4[68:102)~W4[71:105), or trimmed E4[69:102)~W4[72:105), as equal input words
is an explicit hypothesis. No other equalities or input alphabet cap.

Preliminary four-edge certificate found during diagnostic: transported initial
slot map has 35->44->35 and 57->58->37. Initial slot tokens: 0 blank, c+1 tile c.
These integers are identifiers, not field coordinates or plaintext.

Falsifier: any fractional-linear motion with an exact 2-cycle is an involution,
in every field. It cannot also have the three-distinct-vertex chain. Audit all
four raw edges and the shared relative-frame premise. No search, no fitted key.
Budget <60 seconds. No statistical selection claim; data previously exposed.

Controls/recovery: this is an algebraic certificate, not unknown-key recovery.
Two fresh full-shape 37-command projective sources with arbitrary tile charts,
distinct per-panel reset frames and planted H3 equal inputs must retain their
true transported frame maps. Exact finite-field PGL enumerations over primes
2,3,5,7,11 validate the cycle lemma without rejecting any true action. Explicit
non-projective permutation carrying the four edges demonstrates scope.

Independent auditor reconstructs token traces using physical boards, checks
producer traces/maps/certificate/source frames, and directly checks all maps
swapping normalized points 0 and infinity over F83. No holdout prediction is
claimed. Record hashes, ledger entry, and verify baseline afterward.
