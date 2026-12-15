"""東日本と西日本の境目の線の定義 (出典つき)。03_population_split.py が読む。

各線は「メッシュ 1 つ (lon, lat, 県コード, 市町村コード) を受け取り 'E' / 'W' / 'M' (混在) / None (定義なし) を返す関数」。
精度は 'pref' (県単位)、'muni' (市町村単位の例外あり)、'line' (緯度経度の折れ線、誤差 数 km) で書く。
出典は research/trivia.md と research/findings.md の「線の一覧」に原文の場所を書く。
"""

def interp(poly, lat):
    """折れ線 poly [(lon, lat), ...] (lat の降順) から、緯度 lat での経度。範囲外は端の値。"""
    if lat >= poly[0][1]:
        return poly[0][0]
    if lat <= poly[-1][1]:
        return poly[-1][0]
    for (x1, y1), (x2, y2) in zip(poly, poly[1:]):
        if y2 <= lat <= y1:
            return x1 + (x2 - x1) * (lat - y1) / (y2 - y1)

# 糸魚川静岡構造線 (おおよそ。姫川、松本盆地の西縁、諏訪湖、釜無川、早川、安倍川)
ISTL = [(137.86, 37.04), (137.90, 36.78), (137.86, 36.70), (137.85, 36.50), (137.88, 36.25),
        (138.03, 36.07), (138.13, 35.98), (138.27, 35.88), (138.40, 35.75), (138.33, 35.40),
        (138.37, 35.10), (138.38, 34.95)]
# 富士川 (静岡県内、河口から山梨県境まで)
FUJI = [(138.47, 35.33), (138.53, 35.28), (138.56, 35.22), (138.60, 35.18), (138.635, 35.12), (138.64, 34.9)]

def P(code5):
    return int(code5[:2])

EAST_17 = set(range(1, 16)) | {19, 20}          # NTT 東日本の 17 都道県
SHOUNAI = {'06203', '06204', '06426', '06428', '06461'}  # 鶴岡、酒田、三川、庄内、遊佐
WAKASA = {'18204', '18442', '18481', '18483', '18501'}   # 小浜、美浜、高浜、おおい、若狭
IGA = {'24208', '24216'}                                   # 名張、伊賀

def freq(lon, lat, c5):
    p = P(c5)
    if p in set(range(1, 16)) | {19}:
        return 'E'
    if p == 22:
        return 'E' if lon > interp(FUJI, lat) else 'W'
    return 'W'

def istl(lon, lat, c5):
    return 'E' if lon > interp(ISTL, lat) else 'W'

def dialect(lon, lat, c5):
    p = P(c5)
    if c5 == '22221':  # 湖西市は浜名湖の西
        return 'W'
    return 'E' if p in EAST_17 | {22} else 'W'

def ntt(lon, lat, c5):
    return 'E' if P(c5) in EAST_17 else 'W'

def meti(lon, lat, c5):
    return 'E' if P(c5) in EAST_17 | {22} else 'W'

def jma(lon, lat, c5):
    return 'E' if P(c5) <= 24 else 'W'

def donbei(lon, lat, c5):
    p = P(c5)
    return 'E' if (p <= 15 or 19 <= p <= 24) else 'W'

def zoni(lon, lat, c5):
    p = P(c5)
    if p == 47:
        return None  # 沖縄は雑煮を食べない地域として調査から除かれる
    if c5 in SHOUNAI or c5 == '03209':
        return 'W'   # 丸餅の飛び地
    if p == 39:
        return 'E'   # 高知は角餅が主流
    if p in {17, 18, 21, 24, 30}:
        return 'M'   # 岐阜、石川、福井、三重、和歌山は両方
    return 'E' if p <= 23 else 'W'

def sangen(lon, lat, c5):
    if c5 in WAKASA or c5 in IGA:
        return 'W'
    return 'E' if P(c5) <= 24 else 'W'

def escalator(lon, lat, c5):
    p = P(c5)
    if p in {27, 28}:
        return 'W'
    if p == 26:
        return 'M'
    return 'E'

def make_beef(ratio_by_pref, th=2/3):
    def beef(lon, lat, c5):
        return 'W' if ratio_by_pref[c5[:2]] >= th else 'E'
    return beef

LINES = [
    # (id, 名前, 関数, 精度)
    ('freq', '電気の周波数 50/60 Hz (電力会社の区域とほぼ同じ)', freq, 'line+pref'),
    ('istl', '糸魚川静岡構造線', istl, 'line'),
    ('dialect', '方言の東西境界 (糸魚川・浜名湖線)', dialect, 'pref'),
    ('ntt', 'NTT 東西 (法律の別表、JR 東日本の区域もほぼ同じ)', ntt, 'pref'),
    ('meti', '経済産業局 (関東局と中部局)', meti, 'pref'),
    ('jma', '気象庁 全般季節予報の東日本と西日本', jma, 'pref'),
    ('donbei', 'どん兵衛の東西の味の販売区域', donbei, 'pref'),
    ('zoni', '雑煮の餅 (角と丸)', zoni, 'muni'),
    ('sangen', '古代の三関 (関の東 = 関東)', sangen, 'muni'),
    ('escalator', 'エスカレーターで立つ側 (右に立つのは大阪と兵庫)', escalator, 'pref'),
    ('beef', '牛肉と豚肉 (家計調査、牛肉の支出が豚肉の 3 分の 2 以上を西)', None, 'pref'),
]
