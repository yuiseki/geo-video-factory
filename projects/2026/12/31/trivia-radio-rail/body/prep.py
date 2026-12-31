"""移動に使う地面の絵を先に作る。python3 prep.py <何番目> <全部で何本> (並べて流すため)"""

import sys

import flight as F
import render as R

i, n = map(int, sys.argv[1:])
if i == 0:
    F.nation()
for s in R.make.ALL[i::n]:
    F.grounds(s)
