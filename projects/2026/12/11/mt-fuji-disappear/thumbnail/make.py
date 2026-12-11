"""Thumbnails (1280x720 JPG under 2 MB). a, b, c from out/thumbnail/{a,b,c}-hero.png (thumbnail/compose.py);
d (S4, the map of Tokyo's 富士見坂) from out/thumb-map/frames/00001.jpg (shots/thumb-fujimizaka-map.json).

    python thumbnail/make.py      # writes out/thumbnail/{a,b,c}.html, then node thumbnail/shoot.mjs shoots them
"""
from pathlib import Path

P = Path(__file__).resolve().parent.parent
OUT = P / 'out/thumbnail'

BASE = """<!doctype html><html lang="ja"><head><meta charset="utf-8"><style>
* { box-sizing: border-box; margin: 0; padding: 0; }
body { width: 1280px; height: 720px; overflow: hidden; background: #0b111a; position: relative;
  font-family: "Noto Sans CJK JP", sans-serif; color: #fff; }
.hero { position: absolute; left: 0; top: 0; width: 1280px; height: 720px; }
.h { position: absolute; font-weight: 900; line-height: 1.08; letter-spacing: -0.02em;
  -webkit-text-stroke: 3px rgba(0,0,0,0.85); paint-order: stroke fill;
  text-shadow: 0 6px 22px rgba(0,0,0,0.7); }
.y { color: #ffd84a; }
.kick { position: absolute; font-weight: 900; font-size: 34px; background: #ffd84a; color: #111;
  padding: 6px 18px; border-radius: 6px; }
.tag { position: absolute; font-weight: 700; font-size: 24px; background: rgba(10,16,28,0.78); color: #fff;
  padding: 4px 14px; border-radius: 6px; border: 2px solid rgba(255,255,255,0.7); }
.credit { position: absolute; left: 24px; bottom: 14px; font-size: 15px; font-weight: 500;
  color: rgba(255,255,255,0.85); text-shadow: 0 0 4px #000; }
.scrim { position: absolute; inset: 0; }
</style></head><body>
<img class="hero" src="HERO">
BODY
<div class="credit">CREDIT</div>
</body></html>"""

CASES = {
    'a': ('a-hero.png', """
<div class="scrim" style="background: linear-gradient(180deg, rgba(5,10,20,0.78) 0%, rgba(5,10,20,0.35) 38%, rgba(5,10,20,0) 55%)"></div>
<div class="kick" style="left: 44px; top: 34px">東京・日暮里「富士見坂」</div>
<div class="h" style="left: 34px; top: 88px; font-size: 108px">「<span class="y">富士山</span>」が、<br>消えた？</div>
<div class="tag" style="left: 600px; top: 446px">▲ 計算で求めた、ビルの裏の富士山</div>
"""),
    'b': ('b-hero.png', """
<style>.hero { left: 230px; } body { background: #0a1220; }</style>
<div class="scrim" style="background: linear-gradient(90deg, rgba(5,10,20,0.95) 0%, rgba(5,10,20,0.85) 22%, rgba(5,10,20,0) 46%)"></div>
<div class="kick" style="left: 40px; top: 40px">100km 先を透視</div>
<div class="h" style="left: 30px; top: 112px; font-size: 96px">「<span class="y">富士山</span>」は<br>ビルの<br>裏にいる？</div>
<div class="tag" style="left: 40px; top: 548px">東京・日暮里「富士見坂」から</div>
"""),
    'c': ('c-hero.png', """
<div class="scrim" style="background: linear-gradient(0deg, rgba(5,10,20,0.88) 0%, rgba(5,10,20,0.55) 30%, rgba(5,10,20,0) 52%)"></div>
<div class="kick" style="left: 24px; top: 24px">今</div>
<div class="kick" style="left: 664px; top: 24px; background: #7fe3ff">ビルを消すと…</div>
<div class="h" style="left: 32px; top: 452px; font-size: 100px">「<span class="y">ビル</span>」を消したら、<br>富士山は戻る？</div>
"""),
    'd': ('../thumb-map/frames/00001.jpg', """
<style>.hero { transform-origin: 900px 300px; transform: scale(1.13); }</style>
<div class="scrim" style="background: linear-gradient(90deg, rgba(5,10,20,0.88) 0%, rgba(5,10,20,0.6) 24%, rgba(5,10,20,0) 44%)"></div>
<div class="kick" style="left: 40px; top: 36px">富士山まで 100km</div>
<div class="h" style="left: 30px; top: 104px; font-size: 86px">「<span class="y">富士見坂</span>」は、<br>1つじゃない？</div>
<div class="tag" style="left: 730px; top: 34px; border-color: #ffd84a">富士山 ▼</div>
<div class="tag" style="left: 40px; top: 620px">○ 富士見坂と呼ばれる坂 (位置は概略)</div>
"""),
    'e': ('e-hero.png', """
<svg class="scrim" width="1280" height="720"><line x1="573" y1="415" x2="150" y2="597" stroke="#1d2533" stroke-width="5" stroke-dasharray="14 10"/><circle cx="573" cy="415" r="13" fill="#ffd84a" stroke="#1d2533" stroke-width="5"/></svg>
<div class="kick" style="left: 24px; top: 214px; background: #e6007a; color: #fff">■ 富士山が見える場所</div>
<div class="h" style="left: 18px; top: 266px; font-size: 78px">富士山、<span class="y">東京の</span><br>どこで見える？</div>
<div class="tag" style="left: 596px; top: 396px">日暮里 富士見坂</div>
<style>.credit { background: rgba(16,22,34,0.7); padding: 2px 8px; border-radius: 4px; text-shadow: none; }</style>
<div style="position: absolute; left: 30px; top: 560px"><svg width="120" height="64" viewBox="0 0 120 64"><path d="M4 62 L48 10 L72 10 L116 62 Z" fill="#5b6b82" stroke="#1d2533" stroke-width="3"/><path d="M48 10 L72 10 L84 25 L74 21 L66 28 L58 20 L48 27 L38 22 Z" fill="#fff"/></svg></div>
<div class="tag" style="left: 26px; top: 626px">富士山 100km</div>
"""),
    'e2': ('e0-hero.png', """
<style>.hero { display: none; } .pane { position: absolute; top: 0; width: 636px; height: 720px; overflow: hidden; }
.pane img { position: absolute; top: 0; left: -560px; }</style>
<div class="pane" style="left: 0"><img src="e0-hero.png"></div>
<div class="pane" style="left: 644px"><img src="e-hero.png"></div>
<div style="position: absolute; left: 636px; top: 0; width: 8px; height: 720px; background: #1d2533"></div>
<div class="kick" style="left: 24px; top: 22px; background: #fff">建物が無いと</div>
<div class="kick" style="left: 668px; top: 22px; background: #fff">今</div>
<div style="position: absolute; left: 0; top: 548px; width: 1280px; height: 172px; background: rgba(16,22,34,0.92)"></div>
<div class="h" style="left: 0; width: 1280px; text-align: center; top: 560px; font-size: 92px">富士山が<span class="y">見える場所</span></div>
"""),
}
CREDITS = {
    'e': '地図: 地理院タイル (淡色地図)、建物: PLATEAU (国土交通省)、富士山頂が見えるかの計算図 (地面に立った目の高さ)',
    'e2': '地図: 地理院タイル (淡色地図)、建物: PLATEAU (国土交通省)、富士山頂が見えるかの計算図 (地面に立った目の高さ)',
    'd': '写真と標高: 地理院タイル、坂の位置: © OpenStreetMap contributors、地理院の住所検索',
}
DEFAULT_CREDIT = '建物: PLATEAU (国土交通省)、富士山: 地理院タイルの標高からの計算図'
for k, (hero, body) in CASES.items():
    (OUT / f'{k}.html').write_text(BASE.replace('HERO', hero).replace('BODY', body).replace('CREDIT', CREDITS.get(k, DEFAULT_CREDIT)))
print('written', ', '.join(f'{k}.html' for k in CASES))
