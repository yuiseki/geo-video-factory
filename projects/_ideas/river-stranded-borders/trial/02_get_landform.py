"""国土地理院「地形分類 (自然地形)」のベクトルタイルを、候補の片の境界が通る所だけ 1 枚ずつ取る。

再現の手順: python3 -I 02_get_landform.py <キャッシュのフォルダ>
  <キャッシュ>/lf/tiles.json は、01 の片の境界を z14 のタイル番号に直した一覧 (03 の --tiles で作る)。
  出典: 国土地理院 https://cyberjapandata.gsi.go.jp/xyz/experimental_landformclassification1/{z}/{x}/{y}.geojson
  並列では取らない。整備されていない範囲は 404 になるので、空として記録する。
"""
import gzip
import json
import pathlib
import sys
import time
import urllib.error
import urllib.request

D = pathlib.Path(sys.argv[1]) / "lf"
(D / "t").mkdir(exist_ok=True)
n = 0
for x, y in json.load(open(D / "tiles.json")):
    f = D / "t" / f"{x}_{y}.json.gz"
    if f.exists():
        continue
    u = f"https://cyberjapandata.gsi.go.jp/xyz/experimental_landformclassification1/14/{x}/{y}.geojson"
    for k in range(3):
        try:
            b = urllib.request.urlopen(u, timeout=40).read()
            break
        except urllib.error.HTTPError as e:
            if e.code == 404:
                b = b""
                break
            time.sleep(5)
        except OSError:
            time.sleep(5)
    else:
        print("fail", x, y, flush=True)
        continue
    f.write_bytes(gzip.compress(b))
    n += 1
    time.sleep(0.1)
print("got", n)
