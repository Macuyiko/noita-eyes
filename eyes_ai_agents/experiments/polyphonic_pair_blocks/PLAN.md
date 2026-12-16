# Joint full-pair coordinate inference, fresh calibration

N299single-entry annealing misses knownbetterkeys. New inference replaces it
with exact whole-card pair coordinate updates: for eachrawlabel, enumerateALL
orderedcharacterpairs (s^2 includingduplicates), Viterbi-decode entiretraining
prefixes with each, and commit strictbest. Existingpair wins ties. All other
83pair blocks fixed duringthat update. Randomcardorder eachsweep. This is a
different candidate proposal/selection method, not extrastarts ofN299. It may
still fail. No language-decoder/objective/alphabet expansion afterevaluation.

Unchanged N299relaxation: two candidates perlabel, independent peroccurrence
branch; no omissionorder/neighbor/sharededge constraints. Same exact4gram-only
Viterbi thenKLprior onselectedpath, samefixedtiepolicy, not jointKLmaximization.
Allorderedpairs retained because branchordering mayaffect tie-selectedpath.
EN37/FI40 lettersdigits-space remain hypotheses, no26cap. FourfreshC/F/carrier
plants sameknownbooks final20pct offsets15000/18000, freshseeds300001/etc.
Preflight lengths, no replacement-resampling-coverageconditioning. Fourstarts
FOURsweeps each=16sweeps/fit, each83*s^2 candidatecalls plusbaseline. 600s
between-sweep safetybound; incompleteUNKNOWN. Starts randomunigramkeys, no
oldfittedkeys/truepairs/plaintextwarmstart. Saveallinitial/end-sweepkeys, ordered
cardupdates/chosenpairs/scores/evaluationcounts. HighestENDSWEEP688prefixscore
freezeskey, tiesearliest; neither reserveciphertext nor plaintext selects it.
Decode fullpanelsafterfreeze for348reserveaccuracy, fullfutureciphercontext
permitted in decoding. Truekeydiagnostics onlyafterselection, notrescue.

Allfourcalibrationsrun. LanguageadmittedONLYbothfreshplants >=90pctreserve and
all16sweepscomplete. Ifadmitted actualsole1036+oneN242copy-bigramEulercontrol
samebudget/framingordinaryfirst. Otherwise actual/controlUNRUN/methodUNKNOWN,
no omission-language exclusion. Actualtargetpreexposed/no unseenhistoricalclaim.
Models first70pctsamebooks; passageheldoutfrommodeltraining, notcrossauthor or
secret source. Unknownfitter takesrows+languagearrays+seedonly.

Beforelarge:12small3char/oneblock sweeps exhaust9pairs using independentPython
DP/scalarcounter; monotonicity, allchosenpair/budget/tie/start-end state checks;
nativeN299DP alreadyaudited, currentdependencyhashesbound. Physicalplant
roundtrips andfullshape1036/688-348 preflight. Independentall64end-sweepkeys
trainingDP-backwardmaximum/Counter/source scores+selection/outputs/accuracy,
all5312committedupdate trace semantics andendkeys (not every production trial
score), toyallcandidateoptima, hashes. Sourcecounts/modelhelpers mayreuse small
currentauditedcodewithsharedpartsdisclosed. No oldworkspace dependency.
Raw0basedheaderinclusivehalfopen; syntheticplantsseparatefromsolecorpus.

Preflight amendment BEFORE any recovery fit: initialfinal10pctFinnishreserve
has15548characters, insufficientfor15000+1036 or18000+1036. Initialplan/runner
preserved. Change ALLfourplant source windows tofinal20pct, retainoffsets-seeds-
methods-budget-gates unchanged. Stilloutsidefirst70pctmodeltraining. No target
outcome, learnedkey or diagnostic accuracy was evaluated before this correction.
InitialpreflightINVALID_SETUP, not failedcipher/learner. No oldsource altered.
