# Separate fixed-family completion batch if wall cap interrupts

Registered while primary target is running, after4900 native rejections.
If a dataset reaches its600-wall-second cap before all6806 fixed charts
are processed, this separate batch may finish only unstarted chart/stages.
Original receipts/caps/statuses stay immutable. This is not a claim that
the original run completed, nor a change of cipher, framing, family or keys.

Apply identically to target and the supplementary matched control when
needed. Additional600wall seconds per dataset. Same deterministic chart
order, prefix5s, projected enumeration60s/128keys. Eligible statuses are
UNPROCESSED_BUDGET (prefix not tried) and UNKNOWN_BUDGET (full stage not
started). Never rerun an attempted full enumeration or native rejection.
Any UNKNOWN_ENUM from an attempted model remains unresolved. Do not add
charts or tune parameter/solver choices. Native per-chart budgets and total
6806-chart fitting/selection counts match controls, even when batch wall
ceilings differ from actual time consumed by earlier completed controls.

Input receipt hash and exact eligible(a,b) list are frozen before calls.
All earlier rejections, key lists and decoded results are copied unchanged.
New training keys are frozen before their reserve check. Earlier reserve
data has already been inspected; no new blind-evaluation claim. Search
order/family cannot depend on that data. Report added statuses separately
and preserve UNKNOWN if any stage is incomplete. No first-key selection.

Positive source recovery and exact per-case verification remain required;
this completion batch is never allowed to repair a failed recovery check
by substituting a known source key. Audit confirms unchanged old records,
eligible coverage, hashes, raw/model bindings, and physical key decodes.
