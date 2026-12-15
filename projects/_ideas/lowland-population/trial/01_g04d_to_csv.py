"""国土数値情報 G04-d (標高・傾斜度5次メッシュ、2011年度版) を 1 本の CSV にまとめる。

データ:
  国土数値情報「標高・傾斜度5次メッシュデータ」2011年度版 (データ基準 2009-05-01)。
  https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-G04-d.html
  5次メッシュ (250 m、国勢調査の 4分の1地域メッシュと同じ 10 桁コード) ごとに、
  基盤地図情報 10 m DEM から算出した平均・最高・最低標高 (m)。商用可。
  1次メッシュごとの zip (169 個) を REPO/tmp/.cache/lowland-population/g04d_zip/ に置く。

方法:
  zip の中の *_ElevationAndSlopeAngleFifthMesh.dbf を標準ライブラリで読み、
  G04d_001 (コード), G04d_002 (平均), G04d_003 (最高), G04d_004 (最低) を書き出す。
  "unknown" は空にする。

使い方:
  python3 -I trial/01_g04d_to_csv.py <g04d_zip_dir> <out_csv>
"""
import csv
import io
import struct
import sys
import zipfile
from pathlib import Path


def read_dbf(buf: bytes):
    n_rec, hdr_len, rec_len = struct.unpack("<xxxxIHH", buf[:12])
    fields = []
    pos = 32
    while buf[pos] != 0x0D:
        name = buf[pos:pos + 11].split(b"\0")[0].decode("ascii")
        flen = buf[pos + 16]
        fields.append((name, flen))
        pos += 32
    for i in range(n_rec):
        off = hdr_len + i * rec_len
        rec = buf[off:off + rec_len]
        if rec[:1] == b"*":
            continue
        p = 1
        row = {}
        for name, flen in fields:
            row[name] = rec[p:p + flen].decode("cp932", "replace").strip()
            p += flen
        yield row


def main():
    zdir, out = Path(sys.argv[1]), Path(sys.argv[2])
    n = 0
    with open(out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["code10", "elev_mean", "elev_max", "elev_min"])
        for z in sorted(zdir.glob("*.zip")):
            with zipfile.ZipFile(z) as zf:
                names = [x for x in zf.namelist() if x.lower().endswith(".dbf")]
                for nm in names:
                    for r in read_dbf(zf.read(nm)):
                        vals = []
                        for k in ("G04d_002", "G04d_003", "G04d_004"):
                            v = r.get(k, "")
                            vals.append("" if v in ("", "unknown") else v)
                        w.writerow([r["G04d_001"], *vals])
                        n += 1
    print(f"rows={n}")


if __name__ == "__main__":
    main()
