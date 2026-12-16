# N671: projected master with whole-swap refinements

Same conditional D33/S8/K41 arbitrary common initial83card deck, raw0 external,
three primary trimmed input-word hypotheses. Retained t=raw t+1. No language,
readout, key-order, offset or equality-policy search. Source generation uses
the complete exposed target prefix topology as structural conditioning.

New inference method: binary position-quotient master from N669/670; retain
all initial-card positions and all variables used by learned exact swap
constraints. Existentially eliminate other degree<=2 variables. Initial
positions AllDifferent from the start. After each first SAT assignment,
reconstruct original positions and independently decode its initial key.
First key physically valid on training AND satisfying all three trimmed input
ties is frozen. Otherwise find all nonselected-card actual-swap violations.
Select the earliest16 unlearned failing edges ordered(depth,parent,child),
then impose the exact transition for EVERY still-live nonselected card on
those edges. Require before!=selectedhead; touched iff before==head+D modp;
after is head+S modp if touched, before+S modp otherwise. Selected-card
transitions are already exact in the binary master. No speculative cuts,
key banning, hints or changed selection after evaluation.

Budget600 nominal total seconds per recovery INCLUDING all builds/elimination
and solves, max64 master iterations, CP-SAT9.15.6755 16workers seed671 and
first SAT each iteration. Tiny oracles may use1worker. Remaining wall budget
passed to native solver; report real elapsed overruns. Save phase logs per
iteration and checkpoint before/after native calls. No competing heavy jobs.

Falsifier for inference: no physical key within budget, UNKNOWN, iteration cap,
or frozen source reserve predictions fail. None excludes the cipher. Any source
INFEASIBLE is an encoding/control problem, not success. Every true physical
key satisfies all learned transitions. Check complete known source physical
positions against projection and learned constraints diagnostically; no source
key/input enters hints, constraints, cut choice or selection.

Correctness before large recovery:100 tiny arbitrary binary CSPs with retained
anchors compare exact enumeration;12 existing5/7card cipher fixtures enumerate
all30960 initial decks, compare physical feasibility and preserve15 valid keys.
Fresh source671000 direct random/greedy head-class coloring with fixed draws,
no optimizer, hints, resampling or coverage repair. Require full83 eyes,
training>=82 eyes and41 heads. All target/topology including reserve previously
exposed; reserve is retrospective, not pristine historical holdout.

Train global0,1,2,6,7,8 =667 retained cells; reserve3,4,5 =360. Freeze first
physical source key, training-only injective head-name alignment, then require
all360 physical reserved heads. Only then actual native training, identical
method/budget/selection. No key enumeration or rescue alignment. Independent
audit replays keys, original master assignments/cuts and selected edge order;
checks source draws, known-key cut admission, tiny enumeration and gate.
Record hashes for corpus/source/input/key/plan/code/model/logs. Ledger afterward.
