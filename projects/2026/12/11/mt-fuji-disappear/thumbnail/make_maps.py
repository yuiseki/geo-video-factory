"""Three map-type thumbnails (mapA side by side, mapB difference, mapC Fuji + map) from thumbnail/simple_map.py.

    <pipeline venv python, with budoux> thumbnail/make_maps.py && node thumbnail/shoot.mjs mapA mapB mapC

Inputs in out/thumbnail: map-A-without.png, map-A-with.png, map-B.png, map-C.png and their .json label positions,
fuji-card.png (crop 470,250,810,400) and fuji-band.png (crop 0,230,800,420 scaled 1.6) of
out/far-tele-ecef/frames/00000.jpg, the computed view toward Fuji.
"""
import html
import json
import math
from pathlib import Path

import budoux

P = Path(__file__).resolve().parent.parent
OUT = P / 'out/thumbnail'

CSS = """<!doctype html><html lang="ja"><head><meta charset="utf-8"><style>
* { box-sizing: border-box; margin: 0; padding: 0; }
body { width: 1280px; height: 720px; overflow: hidden; position: relative; background: #fff;
  font-family: "Noto Sans CJK JP", sans-serif; color: #1d2533; }
.abs { position: absolute; }
.h { position: absolute; font-weight: 900; line-height: 1.08; letter-spacing: -0.02em; }
.ward { position: absolute; transform: translate(-50%, -50%); font-weight: 900; color: #3a4252; white-space: nowrap;
  text-shadow: 0 0 4px #fff, 0 0 4px #fff, 0 0 8px #fff, 0 0 8px #fff; }
.st { position: absolute; transform: translate(-6px, -50%); font-weight: 700; color: #1d2533; white-space: nowrap;
  text-shadow: 0 0 3px #fff, 0 0 3px #fff, 0 0 6px #fff; }
.st::before { content: ""; display: inline-block; width: 10px; height: 10px; border-radius: 50%; background: #1d2533;
  border: 2px solid #fff; margin-right: 6px; vertical-align: middle; }
.eye { position: absolute; width: 26px; height: 26px; border-radius: 50%; background: #ffd84a; border: 5px solid #1d2533;
  transform: translate(-50%, -50%); }
.slope { position: absolute; width: 14px; height: 14px; border-radius: 50%; background: #fff6c8;
  border: 3px solid rgba(29, 37, 51, 0.7); transform: translate(-50%, -50%); }
.kick { position: absolute; font-weight: 900; padding: 4px 16px; border-radius: 6px; }
.credit { position: absolute; font-size: 13px; color: #fff; background: rgba(16,22,34,0.72); padding: 2px 8px;
  border-radius: 4px; }
.leg { position: absolute; font-weight: 900; font-size: 30px; padding: 4px 12px; background: rgba(255,255,255,0.9);
  border-radius: 6px; }
.sw { display: inline-block; width: 30px; height: 26px; border-radius: 4px; vertical-align: -3px; margin-right: 10px; }
.tag { position: absolute; font-size: 16px; font-weight: 700; color: #fff; background: rgba(16,22,34,0.7);
  padding: 1px 8px; border-radius: 4px; }
</style></head><body>
"""
CREDIT = '地図: 地理院タイル (水部)、OpenStreetMap (鉄道)、建物: PLATEAU (国土交通省)、富士山と色の範囲は計算図'
MAGENTA_A = 'rgba(230,0,126,0.55)'
AMBER_A = 'rgba(255,170,0,0.6)'


_PARSER = budoux.load_default_japanese_parser()


def headline(lines: list[str], accent: str, color: str) -> str:
    """Headline HTML: each line is split into BudouX phrases joined by <wbr>, shown with word-break: keep-all,
    so a line that overflows wraps only between phrases. A forced break must fall on a phrase boundary of the
    whole text. The accent word is coloured wherever it appears."""
    whole = _PARSER.parse(''.join(lines))
    bounds, n = set(), 0
    for ph in whole:
        n += len(ph)
        bounds.add(n)
    n = 0
    for line in lines[:-1]:
        n += len(line)
        assert n in bounds, f'line break inside a phrase: {line!r} in {whole}'
    out = []
    for line in lines:
        ph = [html.escape(x).replace(accent, f'<span style="color:{color}">{accent}</span>') for x in _PARSER.parse(line)]
        out.append('<wbr>'.join(ph))
    return '<span style="word-break:keep-all;overflow-wrap:anywhere">' + '<br>'.join(out) + '</span>'


def labels(name: str, dx: float = 0, dy: float = 0, wards=(), stations=(), size=34, ssize=22, eye=True, tree=True, slopes=True,
           nudge=None) -> str:
    """nudge: {label: (dx, dy)} pixels to move a ward or station label off its point, so that labels do not collide
    (a ward label stands for the ward, not for the office's exact position)."""
    nudge = nudge or {}
    j = json.loads((OUT / f'map-{name}.json').read_text())
    html = []
    if slopes:  # other 富士見坂, small and pale, unnamed (positions approximate)
        for x, y in j.get('slopes', {}).values():
            html.append(f'<div class="slope" style="left:{x + dx}px;top:{y + dy}px"></div>')
    for w in wards:
        if w in j['wards']:
            x, y = j['wards'][w]
            x, y = x + nudge.get(w, (0, 0))[0], y + nudge.get(w, (0, 0))[1]
            html.append(f'<div class="ward" style="left:{x + dx}px;top:{y + dy}px;font-size:{size}px">{w}</div>')
    for st in stations:
        if st in j['stations']:
            x, y = j['stations'][st]
            x, y = x + nudge.get(st, (0, 0))[0], y + nudge.get(st, (0, 0))[1]
            html.append(f'<div class="st" style="left:{x + dx}px;top:{y + dy}px;font-size:{ssize}px">{st}</div>')
    if tree and 'スカイツリー' in j['landmarks']:
        x, y = j['landmarks']['スカイツリー']
        html.append(f'<svg class="abs" style="left:{x + dx - 9}px;top:{y + dy - 44}px" width="18" height="46">'
                    f'<path d="M9 0 L13 40 L5 40 Z" fill="#1d2533" stroke="#fff" stroke-width="1.5"/></svg>'
                    f'<div class="st" style="left:{x + dx + 4}px;top:{y + dy - 52}px;font-size:{ssize}px">スカイツリー</div>'
                    .replace('class="st"', 'class="st nodot"'))
    if eye:
        x, y = j['eye']['日暮里富士見坂']
        html.append(f'<div class="eye" style="left:{x + dx}px;top:{y + dy}px"></div>')
    return '\n'.join(html)


def fuji_dir(name: str) -> tuple[float, float, float, float]:
    j = json.loads((OUT / f'map-{name}.json').read_text())
    x, y = j['eye']['日暮里富士見坂']
    fx, fy = j['fuji']
    d = math.hypot(fx - x, fy - y)
    return x, y, (fx - x) / d, (fy - y) / d


NODOT = '<style>.nodot::before { display: none; }</style>'

def main() -> None:
    # A: side by side, the same window, scale and orientation on both sides
    wards_a = ['足立区', '荒川区', '台東区', '墨田区', '北区', '文京区', '豊島区', '新宿区', '渋谷区']
    st_a = ['日暮里', '北千住', '池袋', '新宿', '渋谷']
    nudge_a = {'台東区': (-12, -8), '文京区': (-30, 10), '荒川区': (10, -8), '墨田区': (20, 30), '新宿区': (0, -26), '渋谷区': (0, -30), '豊島区': (-40, 12)}
    A = CSS + NODOT + f"""
    <div class="abs" style="left:0;top:0;width:1280px;height:180px;background:#14203a"></div>
    <img class="abs" src="fuji-card.png" style="left:24px;top:20px;width:320px;height:141px;border-radius:8px">
    <div class="tag" style="left:30px;top:134px">計算図</div>
    <div class="h" style="left:374px;top:10px;width:892px;font-size:80px;line-height:1.0;color:#fff">{headline(["富士山、", "東京のどこで見える？"], "富士山", "#ff5fae")}</div>
    <img class="abs" src="map-A-without.png" style="left:0;top:180px">
    <img class="abs" src="map-A-with.png" style="left:644px;top:180px">
    <div class="abs" style="left:636px;top:180px;width:8px;height:540px;background:#14203a"></div>
    <div class="abs" style="left:0;top:180px">{labels('A-without', 0, 0, wards_a, st_a, 30, 20, nudge=nudge_a)}</div>
    <div class="abs" style="left:644px;top:180px">{labels('A-with', 0, 0, wards_a, st_a, 30, 20, nudge=nudge_a)}</div>
    <div class="kick" style="left:16px;top:196px;font-size:40px;background:#fff;border:4px solid #14203a">建物なし</div>
    <div class="kick" style="left:660px;top:196px;font-size:40px;background:#14203a;color:#fff">建物あり</div>
    <div class="credit" style="left:12px;top:694px">{CREDIT}</div>
    """

    # B: one big difference map
    x, y, ux, uy = fuji_dir('B')
    B = CSS + NODOT + f"""
    <img class="abs" src="map-B.png" style="left:0;top:0">
    <div class="abs" style="left:0;top:0;width:860px;height:250px;background:linear-gradient(180deg,rgba(255,255,255,0.95),rgba(255,255,255,0.75) 70%,rgba(255,255,255,0))"></div>
    {labels('B', 0, 0, ['足立区', '荒川区', '台東区', '墨田区', '北区', '文京区', '豊島区', '葛飾区'], ['日暮里', '北千住', '池袋'], 34, 22)}
    <svg class="abs" style="left:0;top:0" width="1280" height="720"><line x1="{x}" y1="{y}" x2="{x + ux * 1400}" y2="{y + uy * 1400}"
     stroke="#14203a" stroke-width="5" stroke-dasharray="14 10"/></svg>
    <div class="abs" style="left:14px;top:500px;width:262px;padding:8px;background:#14203a;border-radius:10px">
      <img src="fuji-card.png" style="display:block;width:246px;height:108px;border-radius:6px">
      <div style="color:#fff;font-weight:900;font-size:22px;margin-top:4px">↙ 富士山は 100km 先</div></div>
    <div class="h" style="left:24px;top:18px;width:860px;font-size:76px">{headline(["富士山、", "東京のどこで見える？"], "富士山", "#e6007e")}</div>
    <div class="leg" style="left:900px;top:20px"><span class="sw" style="background:{MAGENTA_A};border:3px solid #8f0050"></span>今も見える</div>
    <div class="leg" style="left:900px;top:78px"><span class="sw" style="background:{AMBER_A};border:3px solid #9e6900"></span>建物がなければ見える</div>
    <div class="credit" style="left:12px;top:694px">{CREDIT}</div>
    """

    # C: the computed Fuji on top, today's map below
    C = CSS + NODOT + f"""
    <div class="abs" style="left:0;top:0;width:1280px;height:260px;overflow:hidden">
      <img class="abs" src="fuji-band.png" style="left:0;top:-44px;width:1280px;height:304px"></div>
    <div class="tag" style="left:1080px;top:226px">計算図</div>
    <div class="h" style="left:24px;top:22px;font-size:72px;color:#fff;-webkit-text-stroke:3px rgba(20,32,58,0.9);paint-order:stroke fill">この富士山、<br><span style="color:#ff5fae">東京のどこで見える？</span></div>
    <img class="abs" src="map-C.png" style="left:0;top:260px">
    <div class="abs" style="left:0;top:260px">{labels('C', 0, 0, ['足立区', '荒川区', '北区', '葛飾区'], ['日暮里', '北千住', '王子'], 34, 22, tree=False)}</div>
    <div class="leg" style="left:24px;top:600px"><span class="sw" style="background:rgba(230,0,126,0.6);border:3px solid #8f0050"></span>富士山が見える場所</div>
    <div class="credit" style="left:12px;top:694px">{CREDIT}</div>
    """

    for k, html in (('mapA', A), ('mapB', B), ('mapC', C)):
        (OUT / f'{k}.html').write_text(html + '</body></html>')
    print('written mapA.html, mapB.html, mapC.html')


if __name__ == '__main__':
    main()
