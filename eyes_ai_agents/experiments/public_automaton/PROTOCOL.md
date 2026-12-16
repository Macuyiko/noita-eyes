# N60 — original 25-cell automaton replay and conditional all-seed boundary

## Exact model and question (before canonical replay)

N59acquired original public `automaton/init.lua` and `machine.lua` at requested
short commit2eee005from git.ignore.pl/noita-eyes. These are inspectable authored
proposals, NOTauthenticated Noita construction. Public Python replay/report is
known NEGATIVEbefore this experiment; expected complete outputs already exposed.
Reproduce, do not inherit its correctness/meaning or tune another variant.

Use ONLYoriginal five Lua25cell pull permutations, digit0pivot/1up/2right/3down/
4left. Each canonical numeric symbol xbecomes ordered directions
(x//25,(x//5)%5,x%5). Apply all three in that order. Every panel resets to
`abcdefghijklm opqrstuvxyz`. After zero-based trigramt, emit zero-based cell18
when t%3==1, cell2otherwise. All first/header symbols ordinary; no alternative
seed, operator, slot phase, order, omitted marker or language fit. No execution
or import of external Lua/Python; write two independent local implementations.

Questions:
1.Does literal source replay reproduce all nine published strings, and do they
  supply a complete meaningful plaintext? Published gibberish is not repaired.
2.Can an arbitrary initial seed repair the THREEsame historical plaintext-word
  alignment hypotheses used in N01/N19/N35, with the operations/schedule fixed?
  Those hypotheses are NOTciphertext observations or proven equal plaintext:
     E2[39:71) = E2[74:106)
     E4[57:90) = E5[58:91)
     E4[68:102) = W4[71:105).
  Equality here means identical decoded characters, not just isomorphic words.

## Conditional all-seed reduction and falsifier

Run the same fixed machine with identity labels0..24instead of supplied letters.
Let traceI_m[t]be the original cell emitted. Any shared arbitrary seed function
S:{0..24}->ANYalphabet gives plaintext S(I_m[t]). For an INJECTIVEseed, all
plaintext equality patterns are invariant under changing the seed; a seed
permutation cannot repair them. For unrestricted homophonic seed, each assumed
aligned plaintext equality contributes S(I_left)=S(I_right). Its connected
components give the EXACTnecessary/sufficient seed-equality partition.

Freeze two scopes: training equalities are those with BOTHpositions inside the
firstfloor(2n/3)of their panel (688cells); all other pairs are evaluation. Report
prefix components/forest, evaluation pairs entailed versus new merges, full
components/forest. If full graph connected, ONLYconstant seeds are compatible;
constant is COMPATIBLEnot UNSAT. If disconnected, report surviving nonconstant
freedom, not a fitted seed/key. No model changes after this outcome. Failure
under an unproved plaintext alignment does NOTunconditionally exclude the cipher.

Fixed-seed physical output and all-seed conditional partition are separate
findings. No English/Finnish identification, language likelihood, optimizer,
native solver, fitted seed or actual unknown-key recovery in N60.

## Finite verification/recovery/control budget

-Check all5actions against an independent geometric9|7|9implementation on
 identity25cells; right/left inverse, down order2, pivot order4, up order6.
-Enumerate all125direction triples from identity, phases0/1/2, and all25possible
 initial cell markers, comparing physical list and inverse position-table replay.
 These tests include unobserved values83..124as explicitly SYNTHETICmechanics,
 never substitute them for the canonical analysis corpus.
-64tiny equality graphs: n=2+i%5, Random(seed('tiny',i)), n+1edges from two
 distinct uniformly sampled vertices; enumerate ALL2^ncolor assignments. Literal
 edge satisfaction iff components are constant. Check injectivity as its own
 predicate, not a language assumption.
-32fresh full-size mechanical/partition plants. Seed(role,i)=first4SHA256bytes
 big-endian of N60|2026102960|role|i masked31bits. Random(seed('plant',i)) first
 shuffles color list[i%5 for i0..24], then draws canonical-length raw rows
 uniformly0..82without adjacent doubles (uniform among82other labels). Compute
 first PREFIXoccurrence of each identity cell. If missing any cell, record
 UNKNOWN_COVERAGEand do not replace. For each color, use smallest cell as anchor
 and its other4cells; their prefix occurrences define20TRUEsupplied equality
 constraints. Recover exact25cell color partition modulo renaming; check all
 frozen348suffix outputs modulo the prefix-derived color renaming. Supplied
 equalities are calibration inputs, not ciphertext-only recovery or cribs.
-16same unchanged N44count/context/equality-preserving controls, previously
 prepared/admitted by N58. Compute identical traces/partitions/forests/scopes;
 no fitting on real or controls, no significance claim if all collapse. Keep
 all534pinned values and within-panel equality/split histograms unchanged.
-16internal CELLrenumberings of fixture0: transport all5actions, seed and both
 read slots; physical outputs must be invariant. This is not raw-trigram
 relabeling invariance (direction labels have fixed semantics here).
-Negatives: wrong source hash, reversed digit order, shifted output phase,
 omitted first symbols, invalid equality forest, assumed plaintext identities
 promoted to observations, and constant compatibility mislabelled UNSAT.

Independent checker imports no new producer or acquired code. Use explicit
row/column geometry and inverse position-table physical mechanics, BFSrather
than producer DSUfor equality classes/forest verification, literal source output
parse, independent seed/input/control regeneration and tiny truth enumeration.
Check every32plant/17target-control stream cell, every forest edge/source pair,
counter/hash/scope and cell-conjugation. No claimed independent human review.

## Inputs, evaluation, stop and full objective

Sole analysis corpus data/corpus.json FULL1036cells SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276;
zero-based/header-inclusive/half-open. N59source body bytes/receipt hashes are
inputs, not executable dependencies; pin source action/key/trace/result hashes.
No extra HTTPrequest. All actual/source outputs previously exposed; canonical
comparison is retrospective reproduction, not an unseen prediction. Hypothesis
evaluation pairs that follow transitively from training constraints are entailed,
not independent replications or validated plaintext equalities.

Stop after this finite replay/theorem/controls/recovery audit. Preserve fixed
public negative, constant witnesses, missing coverage/UNKNOWNs and assumptions.
Add scoped ledger entry; review ledger-only manifest; run python -B verify.py.
Full actual mechanism/key, meaningful complete nine-panel plaintext and
independent distinguishing solution validation remain unfinished unless real
artifacts independently satisfy those requirements. Do not close the goal for
source replay or a conditional exclusion.
