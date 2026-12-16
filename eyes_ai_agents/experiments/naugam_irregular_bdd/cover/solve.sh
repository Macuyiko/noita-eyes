set -eu
i="$1"
cat /data/header /data/payload /data/group$i.unit >/tmp/input.cnf
sha256sum /tmp/input.cnf
rc=0
timeout 220 /opt/painless/solvers/cadical/build/cadical --lrat /tmp/input.cnf /tmp/full || rc=$?
echo solve_exit $rc
[ $rc = 20 ] || exit $rc
rc=0
timeout 100 /tools/lrat-trim /tmp/input.cnf /tmp/full /data/group$i.lrat || rc=$?
[ $rc = 20 ] || exit 3
rc=0
timeout 100 /tools/lrat-trim /tmp/input.cnf /data/group$i.lrat || rc=$?
echo verify_exit $rc
exit $rc
