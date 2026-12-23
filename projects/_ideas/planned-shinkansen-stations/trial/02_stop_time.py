"""1 駅とまると、何分おそくなるか。まっすぐで平らな線路の、仮の計算。

再現の手順: python projects/_ideas/planned-shinkansen-stations/trial/02_stop_time.py
使う値
  起動加速度 2.6 km/h/s (N700 系と N700S)。速くなると出力の限りで加速はにぶるので、「270 km/h まで約 3 分」に合わせる。
  ブレーキは、ふだんの減速として 1.5 から 2.6 km/h/s を振る (仮定)。
  とまっている時間 1 分 (仮定)。通過待ちは、通過列車 1 本で合計 4 分から 6 分とまると置く (仮定)。
"""
def accel_loss(v, a0=2.6, t270=180.0):
    """加速度を、低速は a0 で一定、vc より上は vc/v で小さくなると置き、t270 に合う vc を探す"""
    def run(vc, top):
        u = t = x = 0.0
        while u < top:
            a = a0 * min(1, vc / max(u, 1e-9))
            u += a * .05
            x += u * .05 / 3600
            t += .05
        return t, x
    lo, hi = 20.0, 270.0
    for _ in range(40):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if run(m, 270)[0] > t270 else (lo, m)
    t, x = run(lo, v)
    return t - x / v * 3600, t, x, lo

for v in (260, 270, 285):
    la, t, x, vc = accel_loss(v)
    for b in (1.5, 2.6):
        lb = v / b / 2
        base = la + lb
        print(f"{v} km/h ブレーキ {b}: 加速で {la:.0f} 秒 ({t:.0f} 秒、{x:.1f} km)、減速で {lb:.0f} 秒、"
              f"1 分停車で合計 {(base + 60) / 60:.1f} 分、通過待ち 4 から 6 分で {(base + 240) / 60:.1f} から {(base + 360) / 60:.1f} 分")
