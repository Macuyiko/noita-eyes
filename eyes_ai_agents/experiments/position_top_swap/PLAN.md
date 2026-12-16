# N363: positional top-swap inverse reading

Motivation: user's current clarification favors simple magician-like operations,
not a particular established recipe. Revisit the TOPSWAP interface, not another
shuffle parameter: stored r is POSITION, read D[r]as a latent card, then swap
D[0]/D[r]. Earlier N173..176infer selected positions FROMcard-label ciphertext;
this direction is its inverse and generally differs on the same input stream.
N293front/back insertion and N311prefix reversal do not perform this involutive
swap. This is an explicit new decoder hypothesis, not revision of their results
or evidence that a top-swap cipher is historical. No extra policy/rankorder/
center/clock/password search follows if it fails.

Model:83distinctcards, arbitrarycommoninitialorder C resetperpanel, latentcard
meaning G possiblyhomophonic. Observe numericpositionr0..82, emitG(D[r]), swap
topwithr. Absorb initialorder into H[i]=G(C[i])and run numericidentitydeck;
this is exact because slot operations commute with card relabeling, not a
recovery of C. Two fixed framings h0allraw/h1raw0external and unprocessed;
commonbodyreset/noIVswap. All1036solecorpus retained; h1explicit1027bodycells.
No alphabet26cap or identical-plaintext/isomorph premise.

Languages are hypotheses: pinned N282EN37/FI40lowercaseletters-digits-space
models, first70%prose4gram+monogram objective. Two fresh C/G/carrier keys per
language/framing, seeds363001etc; known cached prose final20%offsets21000/24000,
source availability checked for ALLfixtures before anyfit/no replacement.
These prose passages have prior exposure; only keys/carriers are fresh.
Use observed source characters, at least1alias each, distribute all83cards by
frequency, randomC/G/poolchoices. No rawno-double/coverage/sourcefilter.

Pre-fit mechanics: all21030initialorders/rankwords length0..3 for n2..5;
physicalC vs numericlatentC[id] equivalence and inverse direction roundtrip.
Explicit raw[1,2,1] givespositionalcards[1,2,0]vs card-to-position[1,2,2].
For every modeled output after the first, rawr=0 iff latentcard repeats previous
latentcard; hence0forces a repeated decodedcharacter (converse mayfailwithaliases).
This is a conditional prediction, not justification to rename zeros as letters.

Fit raw[h:floor(2*n/3))only (688or679cells). Carry full decoder state across
split, freeze highest-training map on disk, then evaluate348suffixcharacters.
Eight starts x250000N06proposals perfit;600sbetween-start safety. Two fixture
frozen suffix recoveries must EACH>=90%toadmit that language/framing. Failing
modesactual/controlUNRUN, no reselection/refit. Max8diagnostic+8actual/control
fits=32millionnominal proposals; no alternativetexts/seeds/alphabets afterward.
All actual data preexposed: retrospective, not blind historical forecast.

Control: oneglobalrawlabelpermutation preserving ALLraw equality/copies/isomorphs,
lengths/frequency multiplicities/nodoubles. Purepermutationsfixing0are a gauge of
this model and MUSTNOTbe treated as negative controls. Construct rho fixing0
and shuffling1..82(seed363201), then swap VALUES0and82, so pi(0)=82. This breaks
the distinguished-top index while retaining all label-agnostic structure.
Same fitting/selection budget; onecontrolnotnull/p-value/independentreplication,
and not every transformed nuisance statistic is identical. Coherent full texts
are required, not a few wordlike fragments or a relative score edge.

Independent checker: inverse-position mechanics vsproducerdecklists, source
prose/keyC-G/Hgauge reproduction, exactparentLMhashes verified by independent
N355Counterbuilder, every retained map/scalarscore/selection/freeze/output/
zero-repeat/accuracy/control/input-key-code-plan hashes. No fullproposal or
globaloptimum claim. Raw0based/headerinclusive/halfopen, source offsets explicitly
final20%normalizedcharactercoordinates. Runverify.py/append scopedledger.
