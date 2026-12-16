# After N908: avoid repeating the settled necessary scan

N908finalized: S0 guaranteed-no-doubles/front-window branch excluded for
ALLD1..82/K<=min(D,83-D), arbitrary roots/inputs/full83noncefirst. Fixed
disjoint pairs imply fixed alternating partner. E1card49raw23,49,59 has
DISJOINT gap symbol sets [24:49)/[50:59): direct CT-only contradiction.
All9panels have zero-mate labels;311repeated-label domains audited.
24848tiny physical positives/15448outside-window nonces, full908000source
S0D41K41hasALL83BODYlabels acrosspanels. This repairs the simplistic
'all83labels =>S0impossible' reasoning under unrestricted firstnonces.
S!=0oroverlapping-partner windows remain open. Baseline918entries/26pins/
14testsPASS; lastledgerN908. No jobs active.

IMPORTANTinventory discovery: N500ALREADY did the all6806maximal universal
no-double offsets with repeat endpoint graph relations and common-reset
initial-slot matching. Independent-reset survivors2034; related screens
1834/1852etc. Its basic independent-repeat test is essentially N907's
word-free per-card projection (prefix/suffix cannot add much for K>=3).
DO NOTrescan6806justwithbitsets and label it new progress. Earlier proposed
compiled blanket scan was NOTrun. Zigcompiler exists in N884build.json,
but compiler work is not needed just to reproduce N500.

Potential materially stronger necessary inference for NONZERO S:
FULLsingle-card automaton HEADSUPPORT propagation, sharing the SAMEhead
domain at each observed cell across every tracked card. N500repeat relations
couple only repeat endpoint heads; intermediate passive-capture heads are
existential and mutually inconsistent between cards. N884suffix rootDFS
also does not implement this full GACoverunknown head domains. Inspect
those files/ledger again before claiming novelty. Start ONEunresolved
canonical case83D33S8K41/full83first/no PTguesses, not a new huge sweep.

Prospective exact formulas (need independent tiny proof/controls/frozenplan):
Represent position domains as83bit integers. Let Hcurrent head-domain,
M=rotate(H,D), delta=D+S; F/Bforward/backward position sets percard.
If observedCT==trackedcard:
 forward=rotate(F&H,delta); backward=rotate(B,-delta)&H;
 headSupport=H&F&rotate(Bnext,-delta).
If observedCT!=trackedcard:
 normalblocked = H|M whenpopcount(H)==1;
 normalblocked = H&M whenpopcount(H)==2 andD!=0;
 normalblocked=0whenpopcount(H)>=3or(D0andpopcountH>=2).
 forward=rotate(F&~blocked,S) | rotate(F&M,S-D) (omitsecondD0).
 backward=rotate(Bnext,-S)&~blocked |
          (rotate(Bnext,D-S)&M ifD!=0).
 EmptyHmeans no transition. Alwaysmask83bits/normalizeallshifts.

To derive NONEMISSIONhead support:
A=F&rotate(Bnext,-S). Acounts>=3 =>ALLHnormal-support;
Acount2/D!=0 =>normal-support H&~(A&rotate(A,-D));
Acount2/D0 =>ALLH;
Acount1 =>normal-support H&~(A|rotate(A,-D)); Aempty =>0.
Passive support H&rotate(F,-D)&rotate(Bnext,-S) ifD!=0.
Intersect this support into SHAREDcellH acrossALL83card constraints. Iterate
monotonically until fixedpoint or frozen cap/time; cap means UNKNOWN,
not exclusion. This exposes which emitted symbol MUSTcapture another card,
which independent one-card intervals do not feed into one another.

One common root: maintain initial-position domains for each card,
intersect B0across9panels with currentrootdomain; F0uses that domain.
Optional perfectmatching/Hall check on83label initial domains; don't add
unsupported Régin edge pruning without its own proof. First raw0Hfull83,
bodyH[0,41), no wordties/cribs/nonceheadoutside hint, no free9roots.
Known source899000(with different secondbody input and current-head resync)
shouldretain EVERYtrue head/root/card-position path. Do not force its
source-specific shared unknown words/protected flags onto actual.

If it excludes actual at fixedpoint, save complete propagation reasons and
independently replay each support removal using explicit physical-head
arrays. If it survives, report relaxation only, not witness/key. Any native
recovery attempt using narrowed domains then needs its own control gate;
don't immediately repeat a failed Painless test just for a fewextra clauses.
Controls with arbitrary head subsets and D0/S0 crucial; scalar tiny GAC
against complete physical-key sets verifies no legal truepaths removed.
Freeze budget/stop/controls/coordinates/hashes BEFORE running; allcorpus1036
previously exposed. No more arbitrary phrase guesses or unchanged N500run.
