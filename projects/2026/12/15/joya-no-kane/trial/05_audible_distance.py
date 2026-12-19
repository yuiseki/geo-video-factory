"""梵鐘の音が聞こえる距離の見積もり (簡単な屋外伝搬の式、データは読まない)。

式: L(r) = L0 - 20 log10(r / 5 m) - a * r / 1000 - E
  L0: 鐘から 5 m の騒音レベル。80 dB (テレビ番組の測定、Precious.jp 経由、未照合) と、
      100 m で 60 dB という同じ測定に合わせた 86 dB の 2 通り。
  20 log10: 点音源の倍距離 6 dB (総務省「音響の基礎」)。
  a: 空気による吸収。梵鐘の主な成分は数百 Hz 以下とみて 1 dB/km (ISO 9613-1 の 10 ℃ 付近の値の目安、未照合)。
  E: 地面と建物による余分な減衰。郊外 5 dB、住宅の密集地 10 dB、ビル街 20 dB (仮定)。
聞こえる条件: 鐘は純音に近く、広い帯域の暗騒音より M = 10 dB 低くても聞き取れると仮定する (臨界帯域の考え方、未照合)。
  屋外は L(r) >= 夜の暗騒音 - M (静かな田舎 25 dB、郊外 35 dB、住宅の密集地 40 dB、ビル街 45 dB = 環境基準の夜間 A/B 類型の上限)。
  家の中は L(r) - 窓を閉めた外壁の遮音 (低い音なので 20 dB と仮定) >= 寝室の暗騒音 25 dB - M。
出力: 標準出力と trial/out/audible_distance.csv
使い方: python3 -I trial/05_audible_distance.py
"""
import csv, math
OUT = '/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory/projects/_ideas/joya-no-kane/trial/out/audible_distance.csv'
def L(r, L0, E, a=1.0): return L0 - 20 * math.log10(r / 5) - a * r / 1000 - E
def reach(L0, E, need):
    r = 5.0
    while L(r, L0, E) >= need and r < 50000: r *= 1.01
    return r
M = 10
rows = []
for L0 in (80, 86):
    for env, E, bg in (('静かな田舎', 3, 25), ('郊外の住宅地', 5, 35), ('住宅の密集地', 10, 40), ('都心のビル街', 15, 45)):
        out = reach(L0, E, bg - M); ind = reach(L0, E, 25 + 20 - M)
        rows.append([L0, env, E, bg, round(out), round(ind)])
        print(f'L0={L0} {env}: 屋外で聞こえる {out:,.0f} m / 家の中 {ind:,.0f} m')
with open(OUT, 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['L0_at_5m_dB', 'setting', 'excess_atten_dB', 'outdoor_background_dB', 'outdoor_reach_m', 'indoor_reach_m']); w.writerows(rows)
