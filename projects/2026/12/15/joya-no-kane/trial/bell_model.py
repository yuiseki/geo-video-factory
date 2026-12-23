"""梵鐘の音が聞こえる距離の式と、その条件。03、05、08、09 はここの値だけを使う。

式: L(r) = L5 - 20 log10(r / 5 m) - a * r / 1000 - E
  L5: 鐘から 5 m の A 特性の最大値。90 dB を真ん中、85〜95 dB を幅とする。実測ではなく、
      大熊恒靖の実測値 (鐘から 1 m で約 100〜115 dB、騒音制御 20(1), 1996、38 頁。
      1 m で 95〜105 dB 程度、同 24(3), 2000、185 頁) からの換算と判断。
  20 log10: 点音源の倍距離 6 dB (総務省「音響の基礎」)。
  a: 空気による吸収 1.5 dB/km (ISO 9613-1 の式で 5 ℃、湿度 70 %、350〜500 Hz のあたり)。
  E: 地面と建物による余分な減衰。田舎 13、郊外 15、住宅の密集地 20、ビル街 25 dB。
      小田原の実測 (Shima and Tamura, J. Acoust. Soc. Jpn. (E) 14(3), 1993、186 頁: 鐘楼から 10 m で 98 dB、
      320 m で 40〜45 dB) が、点音源の式より 23〜28 dB 余計に下がっていたことに合わせた。
      田舎と郊外には実測の根拠が無い。
聞こえる条件: 鐘は純音に近く、広い帯域の暗騒音より M = 10 dB 低くても聞き取れると仮定する (裏付ける資料は無い)。
  屋外は L(r) >= 夜の暗騒音 - M。家の中は L(r) - 20 dB (窓を閉めた外壁) >= 寝室の暗騒音 25 dB - M。
"""
import math

LEVELS = (85, 90, 95)
MID = 90
ABSORPTION = 1.5
MARGIN = 10
WINDOW = 20
BEDROOM = 25
# 名前、人口密度の上限 (人/km2)、余分な減衰 E、屋外の夜の暗騒音
ZONES = (("静かな田舎", 1000, 13, 25), ("郊外の住宅地", 4000, 15, 35),
         ("住宅の密集地", 10000, 20, 40), ("都心のビル街", None, 25, 45))
# 感度の確かめ: 田舎と郊外の E を、小田原に合わせる前の 3、5 dB に戻す
EXCESS = tuple(z[2] for z in ZONES)
EXCESS_OPEN = (3, 5) + EXCESS[2:]


def level(r, l5, excess):
    return l5 - 20 * math.log10(r / 5) - ABSORPTION * r / 1000 - excess


def solve(l5, excess, need):
    """L(r) = need になる距離 (m)。単調に下がるので二分法で解く。5 m で足りなければ 0。"""
    if level(5, l5, excess) < need:
        return 0.0
    lo, hi = 5.0, 100000.0
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if level(mid, l5, excess) >= need else (lo, mid)
    return lo


def reach_table(excess=EXCESS):
    """{"out90": (田舎, 郊外, 密集地, ビル街), "in90": ...} を m で返す。"""
    t = {}
    for l5 in LEVELS:
        t[f"out{l5}"] = tuple(solve(l5, e, z[3] - MARGIN) for z, e in zip(ZONES, excess))
        t[f"in{l5}"] = tuple(solve(l5, e, BEDROOM + WINDOW - MARGIN) for e in excess)
    return t


def reach_of(density, reach, cut_mult=1.0):
    """人口密度の配列を、届く距離の配列にする。"""
    import numpy as np
    b = [z[1] * cut_mult for z in ZONES[:3]]
    return np.select([density < b[0], density < b[1], density < b[2]], reach[:3], reach[3])
