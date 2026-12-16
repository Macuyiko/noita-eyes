# N120: unrestricted per-round shuffle-bag homophone pools

Read baseline and ledgerN06/N33/N109/N119. N119EXACTfixedcyclecap contradiction
does not cover per-round reshuffling. N109public card draw is only a primitive,
not evidence of this Noita mechanism. This is a separately frozen broader model,
not retuning N119or inheriting homophones/plaintext/language as facts.

MODEL:83cipherlabels partition into Knonempty static plaintext pools. Singletons
allowed, no maximum size/no fixed3variants/no totalencoder premise. A plaintext
class draws its pool without replacement until empty, then refills; each round
may have ANYpermutation, different every time. Each panel can start in an arbitrary
partial round independently perpool. No skipped/extra draws, membership changes
or advancing a pool for other letters. Main questionK<=30; no language established.

POOL CHARACTERIZATION: project a panel onto candidateP,sizeL. A valid schedule
exists iff some initial partiallengtht in0..L-1 splits it into an initial partial
block, complete Lblocks, final partialblock, with no repeated member in any block.
Fullblocks then containallP. Empty/short projections allowed. This property is
HEREDITARY: project a validPround onto anysubset and each fullround visits that
subset once; partialround projections stay unique. Therefore invalidsubsets safely
prune supersets. Pairvalidity equals a running +/-1 count difference range<=2;
N119fixedcyclewasrange<=1. Neither criterion is a plaintext identification.

ENUMERATION: universeU=labels observed in the named scope. Any global valid key
induces <=Kvalid projected pools onU, by heredity. Build paircompatibility, enumerate
ALLvalid nonempty subsets via ascending-label DFS, intersect compatible candidates
and prune whenever pool-characterization fails in a panel. Save every visited
candidate/validity/phase or first badpanel as an exhaustive tree certificate.
Max200000candidate evaluations/10monotonicseconds PERgraph; terminate and mark
UNKNOWN_INCOMPLETEif exceeded. No increase/retry/DFSvariant after evaluation.
Partial maxima are NEVER upper bounds or exclusions.

DUAL BOUND only if enumerationCOMPLETE: M_v=max valid poolsize containingv,
w_v=1/M_v. For anyvalidpoolP, eachM_v>=|P|, hence sum_{v inP}w_v<=1. Therefore
K>=sum_{v inU}w_v, computed by exact Fraction arithmetic; integer K>=ceil(sum).
If sum>30, exactconditional cap<=30contradiction. Otherwise UNKNOWN_FOR_CAP30,
not a compatiblepartition, key, plaintext or proof of actualfeasibility. Record
allM_v/familyhashes/rationalweights and arithmetic, not just a numerical score.

INPUT/SPLIT: soledata/corpus.json1036symbols SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Samepredeclared4scopes:h0ordinarysymbols prefix[0:floor(2*n/3))688/full1036;
h1unmodeledfirstsymbols retained but analyze[1:floor(2*n/3))679/full1027. Allactual
previously exposed; prefixes first, fullscope separately labeleddiagnostic, not
blindpredictions. Positionszero-based/header-inclusive/half-open; no truncation
or fixture substitution. Label universe restrictions are explicitly projected
pool relaxations, not claims of an absent fullalphabet.

CONTROLS: run actual4scopes. For each scope whose actualenumeration completes,
run SAME200000/10budget on16N98globalrawbijections, regardless of bound outcome.
If actualscopeincomplete, associated controlsUNRUN (no identifying null available).
Max68graphs. This model/family is exactly covariant underglobalrenaming: completed
family/M_v/bound should transport. Controls are mechanical invariances, NOT
independent replications or significance evidence. A control timeout remains
UNKNOWN, not an altered mathematical conclusion. No language/key fitting here.

RECOVERY/CORRECTNESS before target: all20515rawwordslength6overuniverses1..5,
compare prunedenumeration with independent all-subsets predicate; verify hereditary
removal and exact dualbound no larger than brute minimum partition. All8191binary
wordslength0..12verify pair/runningdifference equivalence.16fresh full-length
mechanicalsources (K26/26/27/27/29/29/30/30for eachheaderpolicy), positive random
pool compositions of83, classsampling weighted bypoolsize, arbitraryinitialpartial
and randompermutationrefills, no coverage retries. Verify each truepool/all small
subsets (allifsize<=8,256fixedsamplesotherwise), knownkeyfullroundtrip, no invalid
true pools. Adjacent rawduplicates at roundboundaries are allowed and recorded.
No claim of recoveredunknownkeys from these necessity tests. Allsyntheticdata
explicitly distinct from soleactualcorpus.

AUDIT: independent phase-mask predicate derived from equal-symbol occurrence
pairs and possible block-boundary residues, separate set-based complete subtree
walker. Verify every savedtree decision/prune/pairgraph and exact family/maxima/
weights/bound, all completeactual/controlcovariances, fullknownsource mechanical
replay and tinyoracles. Damage phase/maxpool/bound/tree certificates through the
same validator. If no decisivebound, preserveUNKNOWN; do not add cover/LP/scheduling
or source/LMsearch after evaluation to force result. Record input/sourcekey/code
hashes/caps/seconds/failures; ledgerafter/baselineverify beforebaselineclaim.
No random-with-replacement/generalhomophony/language/deckexclusion or solution.
