# Coordinated aligned-block moves for the unchanged omission model

Model unchanged from N156: unknown shared83orderC; each step restoreC and
remove ONLYpreviousoutput; firstfullcell ordinary; fixed rankmapF. Decode
F[q(c)-1(q(previous)<q(c))]. No cribs/equal-word premises/inputalphabet cap.

New neighborhood: replace the old10percent coupled two-card swap by uniformly
chosen cutsa<b<c in0..83, exchange adjacent C[a:b],C[b:c] AND the same Fblocks.
This preserves eachcard's upperreading F[q(card)] exactly, and lowerreading
predecessor changes at <=3seams. Cross-block order comparisons still change.
The inverse has equally likely cuts, so the old Metropolis rule is retained.
Other50percent map/20adjacentC/20anyC proposals and15to0.5temperature unchanged.
This is a substantive block neighborhood, not more seeds of N156, but not yet
evidenced better recovery. Current small generic scoring helpers reused/hashbound;
no old workspace/framework dependency. Old experiments not edited or rerun.

Fresh four full-nine-shape plants generated/frozen BEFOREfits: en37,fi40
letter-digit-space models from N282 (original pinned source books), two texts
at fixed offsets16000/19000 into last20percent eachsource. No source replacement,
coverage/resampling/adjacency selection. Random unknownC, random82rank pools
for present characters allocated byfrequency; unusedF82assigned0. Cipher
encoder deletesprev physically. All1036cells; sourceplaintext/key never passed
to fitter.16starts x1million perfit/600seconds checkedbetweenstarts.

Beforefits512proposaltrace validates fullscores/deltas/acceptance and aligned-
block preservation including actualkind3moves, plus supplied-key roundtrips.
Each language admitted ONLYif BOTHplants >=90percent frozen348suffix accuracy.
Same688prefix selects allrestart keys, suffix neverselects. Allfourplants run;
failed-language actual/controlUNRUN, UNKNOWNmethod not cipher exclusion.
If admitted fit actual AND oneN242copy-bigram Eulercontrol with SAMEbudget and
framing, no plaintext interpretation solely fromobjective rank. Whole sole1036
target loaded/unchanged; alltarget previouslyexposed/no blind holdout/pvalue.

Allfreshkeys/inputs/model/source/code hashes stored. Independent literal-
deletion decoding and scalarCounter scores of allrestartbestkeys/selection/
frozenfulltexts/accuracy; all512trial and state keys/deltas/Metropolis decisions;
blockmoves verified by recoveringcuts and permutingalignedarrays/no allnative
proposal audit or global-optimum claim. Raw0basedheaderinclusivehalfopen;
train[0:floor2n/3],reserve[cut:n],carryprev atsplit. No newoptimizer settings,
source/seed/alphabet variants after outcome. No claimed solution withoutmeaning.
