set -eu
q="$1"
cat "/out/q$q.header" /case/payload "/out/q$q.units" > /tmp/case.cnf
sha256sum /tmp/case.cnf
rc=0
timeout --kill-after=5 120 /opt/painless/solvers/cadical/build/cadical --lrat /tmp/case.cnf /tmp/full.lrat || rc=$?
echo "solve_exit $rc"
[ "$rc" = 20 ] || exit "$rc"
rc=0
timeout --kill-after=5 90 /tools/lrat-trim /tmp/case.cnf /tmp/full.lrat /tmp/trim.lrat || rc=$?
[ "$rc" = 20 ] || exit 3
cp /tmp/trim.lrat "/out/q$q.lrat"
rc=0
timeout --kill-after=5 90 /tools/lrat-trim /tmp/case.cnf "/out/q$q.lrat" || rc=$?
echo "verify_exit $rc"
exit "$rc"
