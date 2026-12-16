# Reversible quadratic two-register feedback

Model over F83: state(x,y), input p, emit c=r*x+a*y*y+b*y+p,
then state=(y,c). r ranges1..82, a,b0..82:564898 keys. A constant
term can be absorbed into an input-code shift. A global affine numeric
chart z=u*c+v is absorbed into r,a,b and an affine input-code relabeling,
so the same enumeration covers such charts. It does not cover arbitrary
nonlinear raw relabelings or arbitrary feedback lookup tables.

Treat each panel's raw0/raw1 as two observed primers. Decode raw[2:n)
without an initial-state guess. Prefix training raw[2:floor(2n/3)), suffix
thereafter, state carries continuously. Sole corpus full1036 symbols.
Assume at most41 distinct fixed input codes over the training prefixes,
not necessarily contiguous. This is a code-alphabet restriction, not a
proven plaintext alphabet or26-letter assumption. Homophonic use of more
codes is outside the restriction. No plaintext ties or language scoring.
This model does not assert global perfect isomorphism; it tests a different
possible explanation without promoting observed isomorphs to equal inputs.

Exact enumerate all keys. Stop each rejected key at its42nd distinct
prefix code; record every earliest violation index. Fully evaluate all
survivors, choose minimum prefix support then lexicographic key, freeze,
then evaluate suffix input recovery on plants. No cap or model changes
after inspecting target outcomes. Independent scalar first42 replay will
check every rejected target/control key; exact hashes and index convention
recorded. Flattened certificate indices count only concatenated prefix
payload cells; retain raw-coordinate lookup explicitly.

Three fresh full-shape physical plants616000..616002 use random keys,
37 randomly selected noncontiguous input codes and random visible primers.
Require a selected key to recover>=90percent of reserved true codes;
known-key whole-state forward/backward replay passes before fitting.
Same exhaustive budget on plants, actual and one frozen nonlinear global
eye relabeling (seed616555). This control preserves all equality patterns,
repeats and isomorphs, and is checked not to be affine (a model gauge).
Control comparisons descriptive only, no p-value or historical claim.
No actual fits unless all three recovery gates pass.

No timeout planned: finite564898-key enumeration with early rejection.
All target data previously exposed; suffix split is retrospective.
An exclusion names precisely this recurrence/framing/code-cap scope.
