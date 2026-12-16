set -eu
cp /case/actual.cnf /tmp/actual.cnf
sha256sum /tmp/actual.cnf
rc=0
timeout --kill-after=10 600 /opt/painless/solvers/cadical/build/cadical --lrat /tmp/actual.cnf /tmp/refutation.lrat || rc=$?
echo "solve_exit $rc"
[ "$rc" = 20 ] || exit "$rc"
sha256sum /tmp/refutation.lrat
rc=0
timeout --kill-after=10 150 /tools/lrat-trim /tmp/actual.cnf /tmp/refutation.lrat || rc=$?
echo "checker_exit $rc"
exit "$rc"
