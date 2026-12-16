# Joint separator schedules with short rotations

Use the N1218 four-homophone stationary-ordinary model. Put the
four separator phases at consecutive positions on an 83-slot ring.
At a separator rotate the deck by s0 or s1 according to word-length
parity. Test the complete ordered grid s0,s1 in {-2,-1,1,2}, in both
raw reset framings. The reset deck is arbitrary. Keep the N1218 first
boundary histories. Other ordinary pool locations may be arbitrary.

Search word by word using domains of card labels' initial slots.
Ordinary reads exclude the four current separator slots. A separator
binds the selected phase slot. A consecutive separator may use
phase one only when the preceding card now occupies phase zero.
During a word, apply the necessary ordinary-residue condition
after skipping the longest possible initial fallback run. Carry
one injective deck across every panel. A full result at this stage
is separator-schedule compatibility with relaxed ordinary reads.

Use full panel lengths, no plaintext alignments, and 120,000 nodes
or 12 seconds per rule. Before using the target results, verify
known-key controls for two rotation rules, solve those controls
with no given key, and check the search against tiny full-deck
enumeration. A cap is unresolved. If a target survivor is found,
freeze its deck and test exact ordinary-pool completion.
