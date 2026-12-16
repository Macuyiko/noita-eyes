# N750: verified full physical sources matching the actual stutter

**Two complete thirteen-card sources now reproduce the actual fourth passage's
joint repetition/map pattern, while retaining all four input-word equalities.**
These are deliberately constructed known-key calibration traces. No unknown
key was recovered and no actual Eyes fitting or plaintext inference occurred.

The unchanged N735 cipher reads two nonpivot positions i<j, emits their unordered
card pair, then0<-i<-j<-0. Five static auxiliary inputs leave the cards unchanged.
Both sources have all1036cells at the actual9lengths, all83output labels,
no adjacent equal outputs, nine distinct first labels and common[66,5]. They
obey the same four hypothetical input identities; the input-word interpretation
of actual isomorphs is not promoted to an observation.

The fourth map has13distinct source labels,10fixed (8normal,2auxiliary), a
three-vertex path and a separate two-vertex path. Its left16-cell repetition
pattern and the union of both aligned words match actual E1/W1[34:50), up to
a bijective output-label renaming. The actual template was explicitly reused
to construct these sources. The chosen normal/auxiliary split is not an
identified property of the real cipher.

|Source|Other map domains|Other fixed counts|Main component|Fourth map|
|---|---|---|---:|---|
|750000|25/29/27|1/2/2|66|13domain,10fixed,paths3+2|
|750001|24/29/31|2/1/2|65|13domain,10fixed,paths3+2|
|Actual|26/29/27|0/0/0|68|13domain,10fixed,paths3+2|

The sources match the intended fourth-map feature, not all actual constraints
or search difficulty. Their plaintext command alphabets use all71available
commands; no natural-language letter mapping is supplied. They do not calibrate
a smaller plaintext-alphabet restriction.

## Explicit construction and exposure

The first three commands make distinct headers then the common two outputs.
Repeating inverse three-cycles and adding eight length3identity loops brings
every panel to identity at raw33. E1 then emits a static auxiliary while W1
uses normal positions(1,2), yielding relative card action tau=(0,1,2) at raw34.
Choose8fixed pairs among the other10cards,2auxiliaries,and moved pairs from two
distinct tau-orbits. Decode a left word with the exposed actual repetition
pattern; copying its commands supplies the right word and exact map shape.
Union-find copies the other input windows; remaining commands and chart are
randomized, subject to the frozen coverage/no-doubles checks.

The artificial33-step resets, shared word copies, label choices and template
conditioning are disclosed and are not claims about how the actual Eyes were
created. Sources750000/1 both used attempt0, with9/14local word trials. Generation
took0.003s, far below the frozen1000x1000/120s caps; no failed attempt was
discarded after a recovery evaluation. No source-recovery solver has run yet.

## Independent verification

An auditor imports no producer. Using identity-to-position arrays, it infers
every selected pair from the output, verifies its input command, updates all
positions, and reverses all2072moves back to reset. Every prefix reset, all four
word identities and their full constant relative actions are checked. It rebuilds
all maps/components, matches the complete stutter union pattern to actual data,
counts8normal+2auxiliary fixed labels, and reconstructs the3+2nonfixed paths.
All2090boundary pivot domains retain their actual pivot, including panel ends.
Audit PASS. Known-key replay remains retention, not unknown-key recovery.

The sole actual analysis corpus remains data/corpus.json, all1036cells read and
hash-bound. Sources are explicit calibration fixtures. Raw positions are
zero-based/header-inclusive/half-open. Exact code, plan, source, chart, command
and corpus hashes are recorded in result.json/sources.json and the independent
audit receipt. All actual data were previously exposed; no blind prediction,
statistical replication, language, physical mechanism or key is established.
The puzzle remains unsolved.
