# Experiment identifier reconciliation

This frozen experiment uses local ID N85 in its protocol and result index.
At registration, ledger N85 was already occupied by the archived mechanism
synthesis parent-hint pilot. Preserve that entry and register THIS experiment
as ledger N86. The following order_completion experiment is ledger N87 while
its frozen artifacts internally say N86. The directories disambiguate all IDs.
This is bookkeeping only; no frozen trials or gates are changed.

The recorded audit passed with checker SHA256
1c53d1f17e68e05c3453a4fad6bd47ef2cb86e40409bd62443a900e016259c3b.
A later rerun reached its final exclusive-create write and stopped because
results/audit.json already exists. All preceding assertions completed, but
that rerun did not exit successfully. Preserve the original write-once audit;
do not describe the rerun as an additional complete pass.
