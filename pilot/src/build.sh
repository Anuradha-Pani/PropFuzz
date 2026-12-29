#!/bin/bash
# usage: build.sh <tcas|replace>   (run gen.py and seeds.py first)
set -e; cd "$(dirname "$0")"; p=$1; d=../build/$p
(cd $d; ls v*.c orig_*.c tab.c | xargs -P 2 -I{} gcc -std=gnu89 -O2 -flto -w -I../../src -c {})
gcc -std=gnu11 -O2 -flto -Wall -Wno-misleading-indentation -c fuzz.c -o $d/fuzz.o
gcc -O2 -flto -static -o $d/fuzz.exe $d/*.o -lm
