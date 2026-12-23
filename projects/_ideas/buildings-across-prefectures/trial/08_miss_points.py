"""漏れを測る 40 点 (町の境から無作為、乱数の種 20261224) を選ぶ。使い方: python3 -I 08_miss_points.py <C>  出力: C/miss.pkl"""
import pathlib, pickle, random, sys
import numpy as np
C = pathlib.Path(sys.argv[1]); z = np.load(C / "pts.npz")
i = np.flatnonzero(z["kind"] == "町"); s = sorted(random.Random(20261224).sample(i.tolist(), 40))
pickle.dump([dict(x=z["P"][k][0], y=z["P"][k][1], half=50, title=f"{n+1} {z['pair'][k]} 100m以内{z['n'][k]}棟") for n, k in enumerate(s)], open(C / "miss.pkl", "wb"))
