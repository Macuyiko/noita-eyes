# Direct case-sensitive letter/digit homophony, h1only

Test direct static rawsymbol->character mapping, homophones allowed, no state
transform. First rawcell perpanel is explicitly unmodeled metadata (hypothesis).
Allother1027cells modeled, fullsole1036loaded. Frozenprofiles English63=
uppercase26+lowercase26+digits10+space; Finnish69=uppercase29+lowercase29+
digits10+space. CASEPRESERVED, NFC, otherchars->space/collapsewhitespace.
These are hypotheses, not established alphabet counts/caps; no forcedFinnish.
N06lowercase profiles and N172bagmodel do not cover this exact case profile.

Use originalpinnedN06English/Finnishbooks; first70percent trains identical
smoothed4gram+monogram model. NativeN06annealer/currentN282fitwrapper unchanged:
8starts x250000proposals,600seconds betweenstarts, train highestscore only.
Explicitraw[1:floor2n/3]679train /raw[cut:n]348reserve, no crosssplitngrams.
No source/model/key/letter-class variants or extra seeds after evaluation.

Beforeactual twofreshunknown-map carriers perprofile, fullnineRAWshapes with
arbitraryunusedfirstmetadata. Fixedoffsets23000/26000 into last20percent source;
no source replacement/resampling/coverageconditioning. Allocate83homophones
frequencyproportionally, >=2foranycharacter doubled in fixturetext. Select
carrier uniformly excluding previous output, preserving nodoubles. If sources
unavailable/pools>83 reportINVALIDSETUP not newsource. Bothplants >=90percent
reserveaccuracy beforeprofileactual/control fits; otherwise UNKNOWNmethod and
targetUNRUN. Freshkeys not blind literary-source generalization.

If admitted target AND onepinnedN242copy-bigram Eulercontrol get SAMEbudget.
Control preserves full/body split counts/bigrams/endpoints/repeated4gram paths;
onecontrol not pvalue/null or textvalidation. Alltarget exposed, retrospective
split not blind. Falsifier of candidate recovery is badfrozenplaintext/reserve,
not lowrankscore alone; heuristicfailure nevercipher-language exclusion.

Independent normalization, scalarCounter selectedmap scores/selection/text/
plantphysicalpoolreplay/accuracy/controlinvariants and input-key-model-source-
code hashes. Sharedhashboundmodel-tablebuilder, nonselectedrestartmaps notstored
or independently audited. Smallcurrenthelpers only/no oldworkspace/framework.
Raw0basedheaderinclusivehalfopen coordinates; first9unusedcellsexplicit.
