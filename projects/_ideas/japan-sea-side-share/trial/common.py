"""共通の決め方。結果を見る前に research/findings.md の 1 に書いたものと同じ。"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
CACHE = ROOT / "tmp/.cache/japan-sea-side-share"
OUT = HERE / "out"
FONT = ["Noto Sans CJK JP", "IPAexGothic", "sans-serif"]

PREFS = ("北海道 青森 岩手 宮城 秋田 山形 福島 茨城 栃木 群馬 埼玉 千葉 東京 神奈川 新潟 富山 石川 福井 山梨 長野 岐阜 静岡 愛知 三重 "
         "滋賀 京都 大阪 兵庫 奈良 和歌山 鳥取 島根 岡山 広島 山口 徳島 香川 愛媛 高知 福岡 佐賀 長崎 熊本 大分 宮崎 鹿児島 沖縄").split()
CORE = "秋田 山形 新潟 富山 石川 福井 鳥取 島根".split()          # 主の線: 海岸がすべて日本海の 8 県
WIDE = CORE + "北海道 長野 福岡 長崎".split()                    # 広い線: 2020 年の人口の過半の雨が日本海へ
HONSHU = PREFS[1:35]                                             # 青森から山口
# 8 県にほぼ重なる旧国 (鹿角郡は陸中なので入らない。東蒲原郡は越後に入れていない時代がある)
CORE_KUNI = "出羽 越後 佐渡 越中 能登 加賀 越前 若狭 因幡 伯耆 出雲 石見 隠岐".split()
