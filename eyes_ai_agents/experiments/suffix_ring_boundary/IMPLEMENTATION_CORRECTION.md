# Recovering the interrupted result export

The first driver built two formulas concurrently in Z3's default
context. The drop-last builder raised Context mismatch. The drop-first
Boolean worker reached its 60-second cap. Both integer cases completed,
but their ring/status records were still in memory at the exception.
Their native logs and the original code are retained.

Prepare the missing drop-last Boolean formula on the main thread.
Keep the original drop-first Boolean timeout and its generated CNF,
with no retry. Repeat the two short integer calls under the original
budget to capture their records. Persist each result immediately.
No changed policies, domains, or solver settings. This repair was
declared before the resumed execution.
