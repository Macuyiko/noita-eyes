# Two strong maps admit affine83 structure; adding H1 contradicts it

**Constructive pair compatibility and a separate exact conditional triple
exclusion. No recovered cipher/key/plaintext/language.** The two strong maps
alone do not force arbitrary S83actions or establish an affine cipher.

Primary observed maps:

    A: E4[68:102) -> W4[71:105)
    B: W1[29:57) -> E2[34:62)

There is a complete bijection q of all83labels to F83 under which:

    q(A(x)) = 2*q(x)
    q(B(x)) = 4*q(x)+1

Every observed edge satisfies these equations exactly. pair_chart.json provides
the complete witness, derived from result.json and tagged as compatibility only.
These equations apply to q coordinates, not raw symbol numbers or letters.

## Complete normalized primary screen

The raw commutation square proves any common affine completions are noncommuting.
Write their rows x->a*x+b and x->c*x+d. A common affine coordinate change puts
every such pair into exactly one of these forms for its slopes:

* a!=1: shift A's fixed point to0. Noncommutation forces B's new intercept
  nonzero; scale it to1. Rows become(a,0),(c,1),81*82=6642cases.
* a=1: A must be a nonzero translation; set its step to1, then shift B's
  fixed point to0. c!=1, giving81cases of(1,1),(c,0).

Thus6723normalized cases cover this model; no83!chart enumeration is needed.
For each case, graph paths express every point as alpha*component_root+beta.
Loops fix roots or contradict; free roots are exhaustively checked for internal
injectivity. Fixed components cannot collide globally. This necessary screen
retains1333cases for the actual pair. That is NOT a count of complete compatible
charts: separate components still must fit together injectively.

A bounded exact component-packing search returns the first complete pair chart
after11branch-value choices. The witness proves compatibility, not uniqueness
or identification. Twenty-five symbols occur in neither side of either primary
map. Permuting their assigned remaining field values alone gives at least
25!=15,511,210,043,330,985,984,000,000different charts (about83.68bits of freedom)
with identical primary fits. Other component freedoms are additional. These
are chart variants, not demonstrated distinct plaintext solutions.

## Separate H1 sensitivity

Now additionally require the observed self-repeat map

    H1: E2[39:71) -> E2[74:106)

to be an affine row in the SAME q chart. This is an added model hypothesis,
not an observation about plaintext, a validation success, or a reason to choose
a different primary witness. No H2/E4-E5 or stutter interpretation is imposed.

For each viable normalized primary case, the A/B graph loop fixes coordinates
on the same23-label component. H1 has three internal edges there:

    29 -> 20, 49 -> 23, 60 -> 54.

The first two pairs determine H1's unique affine slope/intercept because the
source coordinates are distinct. The third already contradicts1325of1333cases.
The remaining8pass those anchors but contradict the full three-map graph.
The5390primary-screen failures cannot be repaired by adding a map. Therefore
**no shared bijection q into F83 and three affine rows fit H1,H3,H5together**.

This is a different set of assumptions from N04's H1/H2/H3exclusion. It does
not show which alignment has which plaintext, force a larger state group, or
exclude affine actions on other fields/many-to-one projections. Different
initial affine frames are already permitted by arbitrary row parameters;
different per-panel output charts would change the model.

## Calibration and independent audit

All128full p5pair cases agree with exhaustive120q-order oracles. Four fresh
83-point supplied-chart sources return complete compatible primary charts
(12..19packing branches); their generating q and all three affine rows replay.
Their sparse graphs lack enough fixed anchors for the third diagnostic, so
that diagnostic remains UNRESOLVED for those sources, not falsely excluded.
Dense tiny cases additionally exercise positive third-map propagation.

check.py imports no producer. It roots components at different vertices, builds
trees with BFS, then checks independently derived loop equations and all free
root values. It repeats all6723cases per dataset, verifies fixed coordinates,
all complete charts, supplied source truth,128exhaustive tiny oracles and66
positive dense third-map checks. It also replays the original witness under a
global label rename and repeats the exact screen/third conclusion. Audit PASS.
The sources are algebraic calibration, not meaningful-text recovery or matched
statistical nulls. No significance or plaintext-prediction claim.

The initial driver stopped on an overly strict sparse-source assertion before
target evaluation; FAILURES.md preserves that error and correction. The rename
implementation also unnecessarily repeated bounded packing; its output was not
used to select/change the primary witness. These are explicitly recorded and
not counted as additional target evidence. No native UNSAT/timeout is used for
the exact triple exclusion. Original N03/N04results remain unchanged.

All1036solecorpus cells loaded; only named maps constrain each declared stage.
Coordinates zero-based/header-inclusive/half-open. All data exposed, no unseen
holdout, no input alphabet/language/header/reset assumption. Exact input/code/
source-chart/result/checker hashes and canonical witness hashes are retained.
Old workspace unused. Commands: `uv.exe run --no-project python -B
experiments/strong_pair_affine/run.py` and corresponding `check.py`.
