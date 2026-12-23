python3 auto2tree.py q7c m1b h1 e0
cat > trees/y14b.tree <<'T'
K18 +
K19
 K18
L18
 K18
O19
 K18
T
cat > trees/d22.tree <<'T'
D18
 D17
  C16
   D19
    D17 +
   D17
    D16
     D19
      D17 +
 D19
  D17 +
D17
 D18
C16
 D18
D19
 D18
F19
 D18
B19
 D18
A19
 D18
T
cat > trees/z50.tree <<'T'
E19
 A18
  C18 +
  B18
   C18
 C18
  A18 +
  B18
   A18
  A19
   A18
A18
 E19
  B18
   C18
C18
 E19
  A18
   B18
B18
 A18  # Ko at best.
A19
 A18
  E19
   C18
T
cat > buildall.sh <<'T'
python3 build.py y25 01 1
python3 build.py y14b 02 2
python3 build.py z50 03 3
python3 build.py d22 04 1 swap
python3 build.py c30 05 2
python3 build.py c10 06 0
python3 build.py h1 07 3 swap
python3 build.py q7c 08 4
python3 build.py m1b 09 1
python3 build.py e0 10 2 swap
T
sh buildall.sh
for n in 01 02 03 04 05 06 07 08 09 10; do python3 verify.py $n 1 > trees/v$n.txt 2>&1 & done; wait
grep -E "first|winning|nodes|ERROR|note|Error" trees/v01.txt trees/v02.txt trees/v03.txt trees/v04.txt trees/v05.txt trees/v06.txt trees/v07.txt trees/v08.txt trees/v09.txt trees/v10.txt
