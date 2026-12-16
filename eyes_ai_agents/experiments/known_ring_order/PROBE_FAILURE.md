A one-line native-proto inspection using `m.Proto().constraints[-2]` exited1
with `RuntimeError: Access violation - no RTTI data!`. This was an introspection
command on a one-cell toy model, not a recovery worker. Retaining the proto in
a local variable and using a nonnegative index succeeded. These two changes do
not establish which caused the failure. The audit keeps a live proto reference
and uses nonnegative indices. No frozen model, worker, source or fit was changed.
