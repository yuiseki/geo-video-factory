"""地名の読みと語の分布を PNG の地図にする。

データ:
  01_count_names.py が書いた REPO/tmp/.cache/commonest-place-names/oaza.parquet
  (大字・町 1 つにつき 1 行、名前、読み、代表点)
  都道府県の境界: /sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/prefectures.parquet

方法:
  点 1 つが大字・町 1 つ。沖縄と小笠原は枠の外に落ちるので、本土の範囲だけを描く。
  - map_machi_reading.png: 末尾が「町」の名前を、読み マチ (赤) と チョウ (青) で塗る
  - map_machi_hokuriku.png: 同じものを石川・富山・福井に寄せる (藩の境と比べる)
  - map_tani_reading.png: 末尾が「谷」の名前を、ヤ (赤) と タニ/ダニ (青) で塗る
  - map_sawa_tani.png: 末尾が「沢」(赤) と「谷」(青)
  - map_shinden.png: 末尾が「新田」の名前
  - map_top_names.png: 本町、栄町、緑町 など上位の嘉名の点

使い方 (REPO で、01 の後に):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with geopandas --with matplotlib --with pyarrow \
    python -I projects/_ideas/commonest-place-names/trial/02_maps.py
"""
import os
import geopandas as gpd
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
CACHE = os.path.join(REPO, 'tmp/.cache/commonest-place-names')
OUT = os.path.join(HERE, 'out')
os.makedirs(OUT, exist_ok=True)

for f in ['/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc']:
    if os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams['font.family'] = 'Noto Sans CJK JP'

u = pd.read_parquet(os.path.join(CACHE, 'oaza.parquet'))
u['kana'] = u['kana'].fillna('')
pref = gpd.read_parquet('/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/prefectures.parquet')
pref = pref.to_crs(4326) if pref.crs else pref.set_crs(4326)

MAIN = (128.5, 146.2, 30.8, 45.7)


def base(ax, extent=MAIN):
    pref.boundary.plot(ax=ax, color='#999999', linewidth=0.3)
    ax.set_xlim(extent[0], extent[1]); ax.set_ylim(extent[2], extent[3])
    ax.set_aspect(1.25); ax.axis('off')


def two_colour(df_a, df_b, la, lb, title, fname, extent=MAIN, s=2):
    fig, ax = plt.subplots(figsize=(10, 10), dpi=150)
    base(ax, extent)
    ax.scatter(df_b.lon, df_b.lat, s=s, c='#2b6cb0', label=f'{lb} ({len(df_b):,})', linewidths=0, alpha=0.7)
    ax.scatter(df_a.lon, df_a.lat, s=s, c='#e53e3e', label=f'{la} ({len(df_a):,})', linewidths=0, alpha=0.7)
    ax.legend(loc='lower right', markerscale=6, fontsize=12)
    ax.set_title(title, fontsize=15)
    fig.text(0.01, 0.01, '出典: アドレス・ベース・レジストリ (デジタル庁) を加工', fontsize=8)
    fig.savefig(os.path.join(OUT, fname), bbox_inches='tight'); plt.close(fig)
    print(fname, la, len(df_a), lb, len(df_b))


machi = u[u.name.str.endswith('町') & (u.name.str.len() > 1)]
m_ma = machi[machi.kana.str.endswith('マチ')]
m_ch = machi[machi.kana.str.endswith('チヨウ')]
two_colour(m_ma, m_ch, '町=マチ', '町=チョウ', '「〜町」の読み', 'map_machi_reading.png')
two_colour(m_ma, m_ch, '町=マチ', '町=チョウ', '「〜町」の読み (北陸)', 'map_machi_hokuriku.png',
           extent=(135.4, 137.9, 35.3, 37.6), s=8)

tani = u[u.name.str.endswith('谷')]
t_ya = tani[tani.kana.str.endswith('ヤ')]
t_ta = tani[tani.kana.str.endswith('タニ') | tani.kana.str.endswith('ダニ')]
two_colour(t_ya, t_ta, '谷=ヤ', '谷=タニ', '「〜谷」の読み', 'map_tani_reading.png', s=6)

sawa = u[u.name.str.endswith('沢') | u.name.str.endswith('澤')]
two_colour(sawa, tani, '〜沢', '〜谷', '「沢」と「谷」', 'map_sawa_tani.png', s=5)

sh = u[u.name.str.endswith('新田')]
fig, ax = plt.subplots(figsize=(10, 10), dpi=150)
base(ax)
ax.scatter(u.lon, u.lat, s=0.3, c='#dddddd', linewidths=0)
ax.scatter(sh.lon, sh.lat, s=6, c='#2f855a', linewidths=0, label=f'〜新田 ({len(sh):,})')
ax.legend(loc='lower right', markerscale=4, fontsize=12)
ax.set_title('「〜新田」の大字・町 (灰色は全ての大字・町)', fontsize=15)
fig.savefig(os.path.join(OUT, 'map_shinden.png'), bbox_inches='tight'); plt.close(fig)

fig, ax = plt.subplots(figsize=(10, 10), dpi=150)
base(ax)
cols = {'本町': '#e53e3e', '栄町': '#dd6b20', '新町': '#805ad5', '幸町': '#d53f8c', '緑町': '#38a169', '旭町': '#3182ce'}
for nm, c in cols.items():
    d = u[u.name == nm]
    ax.scatter(d.lon, d.lat, s=10, c=c, linewidths=0, label=f'{nm} ({len(d)})')
ax.legend(loc='lower right', markerscale=2, fontsize=12)
ax.set_title('多い名前 上位 6 つ', fontsize=15)
fig.savefig(os.path.join(OUT, 'map_top_names.png'), bbox_inches='tight'); plt.close(fig)

# 北陸の旧国ごとの マチ の割合 (石川: 加賀・能登、富山: 越中、福井: 越前・若狭)
hk = machi[machi.pref.isin(['富山県', '石川県', '福井県'])].copy()
hk['r'] = hk.kana.str.endswith('マチ').map({True: 'マチ', False: 'チョウ他'})
print(hk.groupby(['pref', 'r']).size().unstack(fill_value=0))
hk2 = hk[hk.pref == '石川県'].groupby(['city', 'r']).size().unstack(fill_value=0)
print(hk2.sort_values('チョウ他', ascending=False).head(12))
fk = hk[hk.pref == '福井県'].groupby(['city', 'r']).size().unstack(fill_value=0)
print(fk.sort_values('マチ', ascending=False).head(12))
