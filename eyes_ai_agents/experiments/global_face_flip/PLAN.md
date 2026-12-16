# Global clock plus optional selected-card orientation flip

New explicit paired-card models, distinct from N618. Each ordinary emission
reads the selected card's current front face. After each ordinary step all
41 cards flip, and the selected card flips an additional s times, s0or1.
Card rearrangement is arbitrary. One auxiliary eye J is unknown. Test both
auxiliary policies: it also advances the global flip, or leaves orientations
unchanged. Initial orientation and deck order may vary by panel. No input
alphabet cap, language score or plaintext ties. Fixed-rank move-to-front
versions are reversible and perfectly isomorphic, but only a broader
orientation necessity is tested here.

For consecutive emissions of one card at raw positions i<j, label faces
differ iff (number_of_global_advances_in[i:j)+s) is odd. When auxiliary
advances, the count is j-i; otherwise subtract occurrences of J in[i:j).
This condition is independent of every intervening card rearrangement.
Check every possible J0..82, s0/1, auxiliary policy, and payload start0/1/2.
For each configuration find, if possible, an ordinary eye with no partner
among the81 other ordinary eyes. Save all81 explicit failed-pair witnesses.
This certifies exclusion of that configuration. If no such eye exists,
report UNRESOLVED; no matching or model compatibility is claimed.

Budget finite pair scans, no optimizer/timeouts. Check two fresh physical
full-shape move-to-front plants per s/policy (eight total), preserving every
true face pair at the known J for every framing, and invert all known updates.
Exhaust short event/clock sequences against literal single-card orientation
simulation. Independent audit computes gap advances directly from raw rows,
without producer clock arrays, and checks every stored exclusion certificate.
Apply the same finite certificate search to one fixed global relabeling;
this is invariance, not a statistical null or independent discovery.
All1036 sole-corpus symbols loaded, all previously exposed. Raw positions
zero-based/header-inclusive, intervals half-open. No new lookup/readout
choices or flip rules after evaluation. Record exact hashes.
