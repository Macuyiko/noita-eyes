# Prefix-continuation recovery still fails on both83-card sources

The new staged objective reaches valid short-prefix fits, but NEITHER
83-card control recovers a full key. Exposed899000best142illegal reads,
fresh912000best146; both exactroot/all1036head gates FALSE. Actual Eyes
optimizer UNRUN. These are boundedheuristic failures, not cipher/parameter
exclusions or recovered plaintext. Full puzzle remains unsolved.

| Control | Full illegal reads | Rounds | Proposals | Seconds | True root positions |
|---|---:|---:|---:|---:|---:|
| control0 | 142 | 132 | 34231981 | 10.410 | 21 |
| control1 | 146 | 118 | 30369355 | 9.456 | 8 |

The600-second guards were not reached; each phase stopped according to
its preset prefixzero/32round rule. Maximum256rounds/67108864proposals
percase matched N911's maximum, but actual work was lower because early
stages stopped. No extension, temperature change, extra stage or new
start after evaluation. Sixteenprocessworkers configured; no claim of
16sustained fully busy CPUs or a general runtime ranking.

Hypothesis: full-data virtual-error fitness can reward later reads on a
trajectory that already made an illegal operation. The new procedure
first trains on explicit short body prefixes, then extends horizons
[4,8,16,24,40,64,96,144], with32rounds maximum perphase. Same83D33
RIGHTS8K41/publicfirst83/commonroot, unchanged nativeC/DLL/wrapper and
T=.25*32^(i/15),16384proposal batches. Same starts911100+i/native streams
911200+i/exchange911999asN911. No words, input-chart assumption or keypins.

| Control | Body horizon | Cells scored by phase | Rounds | Phase best | Full best so far |
|---|---:|---:|---:|---:|---:|
| control0 | 4 | 45 | 1 | 0 | 474 |
| control0 | 8 | 81 | 1 | 0 | 436 |
| control0 | 16 | 153 | 1 | 0 | 428 |
| control0 | 24 | 225 | 1 | 0 | 378 |
| control0 | 40 | 369 | 32 | 2 | 289 |
| control0 | 64 | 585 | 32 | 30 | 210 |
| control0 | 96 | 873 | 32 | 96 | 160 |
| control0 | 144 | 1036 | 32 | 142 | 142 |
| control1 | 4 | 45 | 1 | 0 | 464 |
| control1 | 8 | 81 | 1 | 0 | 450 |
| control1 | 16 | 153 | 1 | 0 | 409 |
| control1 | 24 | 225 | 1 | 0 | 372 |
| control1 | 40 | 369 | 18 | 0 | 290 |
| control1 | 64 | 585 | 32 | 21 | 206 |
| control1 | 96 | 873 | 32 | 92 | 169 |
| control1 | 144 | 1036 | 32 | 146 | 146 |

Control0fits through24bodycells/panel but stalls at40. Control1fits through
40bodycells/panel (369cellsincludingheaders) but stalls at64. These partial
fits do NOTidentify the full deck or message. The horizon40zero for the
freshsource coincides with a full-corpus best290illegal reads at that
point. A stage fit is not a source-recovery success or an unseen prediction.

Every stage advances after a complete round finds any prefixzero ORafter
32rounds evenwhen nonzero, exactly as frozen beforehand. ALLcurrent roots
and temperature RNGstreams carry into the nextphase; prefix energies are
recomputed, not roots replaced with selectedbests. Exchanges use ONLYthat
stage energy. Allcurrent/batchbest roots are also scored on full1036for
bookkeeping/finalselection/earlyfullzero; those scores never steer exchanges
or the nextpopulation. Thus fullCTis used in selection; no blind holdout
or statistical forecast is claimed. Finalhorizon144containsALL1036cells.
No silenttruncation or benchmark substitution occurred.

Oldsource899000is byte-identical to N911. Its142versus158there and21true
root positions versus1there are descriptive results on ONEexposedpaired
case, not general algorithm efficacy, plaintext accuracy or significance.
Both selected roots remain INVALIDunder the cipher. Fresh912000supplies
an additional unfitted test, with uniformrandomroot/nonceheads41..49,
safe distinct sibling heads preserving all36actual pair common-prefix
lengths, followed by IIDrandomtails. CTrecurrence patterns NOTmatched.
One seed/no resampling, all83BODYlabels/41BODYheads/full1036. Independent
stationary regeneration replays root, every RNGchoice, all inputs and CT.
No true keys or source-specific unknown words in optimizer requests.

Preflight checks1600seededprefix scores against literal physics plus true
source zero and fullreplays. Independent finalaudit checks ALL8000batch
current/best roots at BOTHstage/fullfitness, everystagepopulationcarry,
RNGcontinuity, globalparity, prefix/fullzero stop rule and exchange using
PREFIXenergies. No implicit best-root warmstart or GTbased stagechoice.
Counts are4224/3776batchendpoints percontrol, total8000, with
two independent objective evaluations each. Audit does NOTreexecute every
productionproposal; unchanged sampler's1000proposal oracle is inherited
with pinned C/DLL/preflight hashes. Audit7.003s, allvalid.

Exact corpus/source/key/words/CT/code/start/horizon/binary/result hashes
in manifest/result/audit. FullsolecorpusSHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Allactualdataalreadyexposed; raw0based/header-inclusive/half-open. No
actual fit, language/key/plaintext identification or historical solution.

Commands: uv.exe run --no-project python -B
experiments/naugam_prefix_tempering/preflight.py, run.py, check.py, report.py.
Do not extend these failed phases or replace their stopping rule after
the fact and call it the same successful experiment.
