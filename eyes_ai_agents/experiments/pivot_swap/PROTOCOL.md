# N173: fixed-pivot persistent swaps and homophonic language recovery

Frozen before mechanics/search/source preparation. Distinct hypothesis only,
not an authenticated Noita mechanism. N09/N40selector-cap/initial-state outcomes
and N172static bag failures remain unchanged. This is NOT ordinary shared
fixed-top plus IV-swap secretly treated as the same model.

Model: common arbitrary initial83card deck C. Full first raw symbol h identifies
pivot position p=C^-1(h). For every body letter select a NONpivot physical slot
r with letter H(r), emit deck[r], then persistently swap deck[r] and deck[p].
Pivot varies by panel header. H is arbitrary homophonic83slot->English26letters.
No relative-to-pivot numerical ranks, extra deck permutation, phase, crib,
plaintext alignment, or assumed homophone identities. A source encoder uses
>=2slots/letter to ensure h cannot block a letter; this is source design, not
a fitted-key total-encoder restriction. Adjacent ciphertext doubles, including
header->firstbody, are mechanically impossible because pivot selection is banned.

Gauge deduction to verify: R(card)=initial card label at its CURRENT slot.
Initially R(c)=c, head=h. For observed c, carrier x=R(c); then R(head)=x,
R(c)=h, head=c. Decode F(x) where F(x)=H(C^-1(x)). Thus unknown C is absorbed
into F; do not claim C or physical H identified. Inverse tracks card at each
initial-label slot and swaps chosen x!=h with slot h. Codec is a bijection from
valid nonrepeat raw bodies to carrier streams avoiding h. Canonical key F costs
83*log2(26)bits plus complete algorithm/header/language/model/selection policy;
physical C is a gauge, not an additional recovered83!parameter. Homophonic
carrier choices remain encoder randomness, not free plaintext evidence.

Mechanics preflight BEFORE fitting: all n2..5 initial-deck permutations, pivots,
and ALLlength4words of nonpivot physical selectors; verify symbolic decoding,
inverse coding, literal physical order, no doubles and correspondence to C[r].
This is161668words/646672bodycells, not a population language test. Include
explicit forbidden pivot/no-repeat rejection and16fresh83card known-key/global
relabel tests; per-panel bijections commute with codec, fixing local h preserves
literal header. Independent checker uses actual deck/list search, not R updates.

Soleactualdata/corpus.json1036symbols unchanged SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Full arrays retained. Decode from original firstsymbol through ENTIREprefix;
fit ONLYcarrier full-position[1:floor(2*n/3))679cells. Never reset codec at suffix
boundary. Wholebody1027, originalsuffix348. Default zero-based/header-inclusive/
half-open; bodyb=fullpos-1 explicitly named. All actual previously exposed,
no untouched historical holdout. Worker inputs contain no suffix or true F.

Fresh calibration: cached N06Gutenberg1661en_letters final20% offsets42000/43500,
1027bodycharacters, no replacement if unavailable. Keys173001/173002, global
renamings173101/173102. Allocate>=2of83raw carrier labels per26letters, remaining
31greedily by full-passagefrequency/(allocated+1), ascending-letter tie; shuffle
labels. Generate independent random physical C from same source RNG; H[pos]=
F(C[pos]). Per panel draw h=rng.randrange83, start deck=C, and choose uniformly
from letter's carrier labels except h. Emit at physical C.index(carrier), swap
with C.index(h). No extra no-double rejection, coverage conditioning or retry.
Record all raw/selector/plain/key/physical-deck hashes and missing labels.

LM unchanged N06English26first70% genericbook Markov3-minus-monogramKL,
679mass monogramtable. Inference is static F on derived carriers, NO bag rule.
8restarts x250000attempts/case,600s between-restart safety. Starts independently
sample each F entry from LMunigrams using PythonRandom173700+r. MT173900+r;
60%single glyph reassign,20%two glyphswap,20%wholeletter-class swap; proposals
uniform glyphs/letters, distinct second chosen by offset. Noops counted. Complete
LM score for every non-noop trial; temperature15->0.5, strict best TRAINscore,
earliest restart ties. No extra head choices: observed h determines pivot.

Before fits: generic sanity text beats constants/unigram,256first-new-source
trace independently replayed with scalar Counter LM and all RNG/score/decisions.
For each source, original+conjugate BOTHfit/freeze BEFOREtruth/suffix evaluation.
Require EACH>=90%679training AND348suffix CHARACTERS. If firstpair fails,
secondpair+actual/control fits UNRUN; if second fails, actual/controlsUNRUN.
Allfour pass before target. Two passages/relabellings are limited calibration,
not four independent samples or general key-identification proof.

Controls prepared BEFORE fits by frozen JOINT conditional rule: for each panel
fix its own raw header plus raw labels ANDderived carrier labels at N15pinned
full positions. Per-panel bijections may shuffle only labels sharing the FOUR
counts(rawprefix,rawsuffix,carrierprefix,carriersuffix). Seeds first4SHA256bytes
of ASCII N173|joint|j,bigendian&0x7fffffff for j0..15. This preserves raw/fullbody
and carrier bothsplit per-label histograms, literal pinned raw/carrier contexts,
all per-panel equality/repetition/state histories, nodoubles and local header.
Explicitly verify codec covariance under each map. A globally one-map control,
identity or duplicate gives no independent conditional comparison: mark UNRUN
under this predeclared rule, no substitute seed/looser condition. Every distinct
non-global control receives SAMEfit/selection budget. If fewer than16distinct
informative controls, report available count and NOcalibrated target rank/pvalue.
Even16is descriptive, not statistical replication of overlapping windows.

After gate fit target plus all admitted joint controls regardless of appearance.
Freeze F before suffix decode/LM/evaluation, retaining complete9bodyoutputs.
Independent physical replay of every raw position verifies codec, not meaning:
any nonrepeat stream is mechanically compatible. A lead requires coherent
complete9texts and retrospective generalization; LM rank/isolated words/replay
alone never solve or establish header role/historical mechanism. No full refit,
new language/header/pivot variants or post-outcome budget/seed changes.

Independent audit: full tiny/physical/gauge checks, source RNG/bodyplaintext/
codecs/controls and prefix-only arrays, all saved initial/best/final keys and
scalar scores/selection/counters/runtime/code/input/key hashes, ALL256trace
steps, literal physical full-prefix/suffix continuity,3damaged artifacts. It
does NOT replay every compiled proposal or prove global optimization. Append
concise ledger and run python -B verify.py. No HTTP/game/foreigncode/contact.
