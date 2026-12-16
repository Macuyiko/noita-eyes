# Unknown-order scalar affine feedback and corrected entry-inclusive word hypotheses

Model: q is an arbitrary bijection of all83raw labels to F83, and the decoded
state obeys x[t+1]=a*x[t]+s(p[t]) with fixed nonzero a and arbitrary fixed
input-value function s. No input alphabet cardinality/language/unit cap.
Different starts/IVs allowed. The three primary isomorph windows are entry
states followed by L-1hypothesized identical input symbols, as corrected in
N236, not Lidentical inputs. Those input identities remain hypotheses.

For paired traces, d[t]=a^t*d[0]. If initial labels differ, d[0]!=0. Any later
aligned state equality is an immediate contradiction. A common repeated state
at positions i,j requires a^(j-i)=1. Enumerate a1..82 against every observed
common-repeat gap. This is not a chosen plaintext alignment fact.

If all admissible slopes reduce to a=1, each window then requires constant
q(right)-q(left)=D_window. Build exact homogeneous linear equations overF83
on83qcoordinates+3Dvariables. Seek a forced collision q(u)=q(v) by checking
all<=3403label differences for rowspace membership; retain original-equation
coefficients as a certificate. No gauge fixes, AllDifferent search, unknown-key
optimizer or inherited N04solver result. If other slopes survive, or no forced
collision is found, report UNKNOWN, not exclusion or a recovered key.

Budget: fixed three existing windows, all82slopes, one linear system and<=3403
rowspace checks; no alignment variants, source/LM fit or larger-state extension.
Full1036solecorpus loaded; only named windows constrain this subtest. Raw
zero-based header-inclusive halfopen; word-relative trace indices separately
named. Full targets already exposed; whole consistency, no blind split/forecast.

Before target: six fresh a=1shared-q/supplied-input triples must never yield
a forced collision; physically replay all. Explicit a=-1period2 and primitive-
order no-repeat cases must retain their true slopes/UNKNOWN, so a=1is not forced
without evidence. An inserted aligned equality with unequal entry states must
reject. Same finite slope/linear budgets for controls; these are mechanics
controls, not statistical nulls/pvalues. Independent checker verifies gap
identities and sums source-backed linear rows using the collision certificate,
not trusting elimination; exact input/q-skey/code/plan/result hashes retained.
This excludes only model PLUS all named repeated-input hypotheses, never a
general affine-feedback family without established plaintext identities.
