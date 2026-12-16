The paired control uses control_source.json fields `key`, `inputs`, and the
newly computed full `rows` at D30/rightS11. Every full row is fitted, with
no train/reserve split. The inherited N850 fields `train`, `cuts`,
`train_labels`, `train_heads` describe the older D33/S8 split and are retained
as source provenance only; they are not used for this experiment's fit or
evaluation. The complete exact source bytes remain in the earlier workspace.

New full rows have1027 cells/all83 labels/no adjacent doubles. Actual and
control each have918 unique prefix edges, and their prefix path arrays are
identical. Independent regeneration checks the new rows from the unchanged
source850001 root and input words.
