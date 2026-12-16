set -eu
g++ -O3 -std=c++17 search.cpp -o /tmp/semilinear
b=32
for a in $(seq 15 -1 0); do
    while [ "$b" -ge 22 ]; do
        stem="window_${a}_${b}"
        /tmp/semilinear 83 "$stem.in" > "$stem.83"
        if head -1 "$stem.83" | grep -q FOUND; then
            echo "$a $b"
            break
        fi
        b=$((b-1))
    done
done
