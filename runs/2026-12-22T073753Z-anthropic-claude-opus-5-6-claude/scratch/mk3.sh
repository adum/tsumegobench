cat > p/s0b.pos <<'T'
first=W def=B
. . . O
. X . X O O
. X X X O . O
. O O X O O
O     O
T
cat > p/u12b.pos <<'T'
first=B def=B
X . X . . O
. O . . O O
. X . X O
O X X X O O
  O O O O
T
cat > p/u12c.pos <<'T'
first=B def=B
X . X . O
. O . . O
. X . X O
O X X X O
O O O O O
T
cat > p/r0b.pos <<'T'
first=B def=B
. X . . . O
. O . . O O
. X X X O
O O X X O
  O X O
    O
T
cat > p/r0c.pos <<'T'
first=B def=B
. X . . O
. O . . O
. X X X O
O O X X O
  O X O
    O
T
cat > p/v26.pos <<'T'
first=B def=B
O . O X X O
. X . . . X O
X X . X O O
O O . X O
  O O O
T
cat > p/v12.pos <<'T'
first=W def=B
. X O . O
. . . X O O
X X . X O O O
O O . O O . O
  O   O O
T
cat > p/v13.pos <<'T'
first=B def=B
. . O X O
O O X X X O
. X X X X O
O . . O O
O O . O
    O
T
for n in s0b u12b u12c r0b; do python3 draft2.py $n > trees/$n.txt 2>&1 & done; wait
for n in r0c v26 v12 v13; do python3 draft2.py $n > trees/$n.txt 2>&1 & done; wait
wc -l trees/s0b.txt trees/u12b.txt trees/u12c.txt trees/r0b.txt trees/r0c.txt trees/v26.txt trees/v12.txt trees/v13.txt
