# Three-card full-trace projection remains too weak to decide S7

N881, original fixed-front Naugam p83/D34/rightS7/K41, common arbitrary root
before raw0, all 1036 cells. No plaintext equalities, language, nonce or hints.

| Input | Selected labels | Initial triples | Surviving common-root triples |
|---|---|---:|---:|
| Actual Eyes | 5,13,60 | 551286 | 257764 |
| Exposed planted control827000 | 70,53,76 | 551286 | 413649 |

One triple per input, highest frequency with ascending-label tie break,
frozen before execution. No triple sweep. Full-layer vectorized recurrence
took 6.346s actual /5.783s control; independent literal-head C enumeration
and comparison took 2.036s/2.269s. Each of the 1036 complete layers per
dataset agrees bit for bit, including every impossible-collision state and
padding bit. Independent root intersections agree. All 1036 known control
trajectory states and its true initial positions survive. C also checks
every transition by literal head enumeration, rather than the Python
category formulas. Zig0.16 native compilation, hashes in build.json.

Preflight checks all initial triple positions on222 small p5/p7 cases,
including every D/S and small-K cases without an untouched head option,
against a literal projected head-history recurrence. Tracked double
negatives reject under three universally no-double parameter settings.
Input/key/code/binary/layer/root hashes and exact coordinates are recorded
in result.json/audit.json. Separate audit replays the full physical control
and repeats both complete independent layer/root comparisons.

This is a necessary relaxation: untracked identities are forgotten after
every step; panel branches make independent choices. Surviving triples
are not full keys, compatible plaintexts, key entropy or a statistical
likelihood. Their counts cannot be treated as independent evidence.
The triple test does not globally dominate N827's two-card prefix-tree
test, which used D33/S8 and sibling capacity constraints. This one tests
a different parameter and retains three-card interaction within each row.

Result: the full three-card projection does not exclude the setting, and
does not repair N880's UNKNOWN or establish compatibility. No held-out
prediction, cipher identification or puzzle solution. Both inputs and old
outcomes were exposed. No unchanged SAT retry or posthoc triple selection.

Budget deviation: the planned 900s whole-process outer watchdog was not
installed. Per-implementation300s checks were enforced; every completed
dataset/implementation took under7s. No timeout or partial result occurred.

Next useful inference would have to retain more of the forgotten identity
or couple projected roots across cards. This result alone does not justify
exhausting all triples or scaling the same projection to more tracked cards.

Commands:

```
uv.exe run --no-project --with numpy python -B experiments/naugam_three_card/project.py
uv.exe run --no-project --with numpy python -B experiments/naugam_three_card/check.py
```
