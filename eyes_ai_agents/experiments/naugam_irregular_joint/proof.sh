set -eu
rc=0
timeout 600 /opt/painless/solvers/cadical/build/cadical --lrat /input/actual.cnf /tmp/full.lrat || rc=$?
echo solve_exit $rc
[ $rc = 20 ] || exit $rc
rc=0
timeout 120 /tools/lrat-trim /input/actual.cnf /tmp/full.lrat /input/actual.lrat || rc=$?
[ $rc = 20 ] || exit 3
rc=0
timeout 120 /tools/lrat-trim /input/actual.cnf /input/actual.lrat || rc=$?
echo verify_exit $rc
exit $rc