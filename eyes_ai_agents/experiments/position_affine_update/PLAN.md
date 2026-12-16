# Rank readout with an input-dependent affine deck update

Read slot x, emit its latent card identity, then replace each new
slot r by the old slot lambda*r+u*x+w modulo 83. Start each panel
with the same ordered card identities. Plaintext can select the
card and the encoder can recover its unique slot. Allow all nonzero
lambda and all u,w. A shared affine change from raw eye to rank is
absorbed into naming the output cards and a new w.

Scan all 564,898 keys in both first-symbol treatments. Use the first
30 raw cells for updates only. Rank keys by collisions of distinct
ordered decoded bigrams on the first seven panels, counting each
shared raw prefix transition once. Freeze the first 16 settings
under lexicographic tie breaking. Evaluate their train-to-reserve
bigram transfer on W4/E5, with the same scoring mask.

Calibrate on two independent 83-card homophonic prose controls of
matching shape, seeded as 113500 and 113501, one pure cut and one
cut with fixed affine reorder. Choose among valid homophones so
raw doubles never occur. Both must uniquely recover the key and
all reserved latent identities before the trial touches the Eyes.
Compare the Eyes with the first eight prespecified N770 Euler
controls, which preserve directed pairs, copied paths, and the
E4/W4 anchor. Use identical rules and budget. If a frozen Eyes key
transfers beyond all controls, retain it for a separately planned
language-identification test. The corpus and split were exposed.
