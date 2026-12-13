"""Chapter 9, 結び (scripts/script.md): the raised wards from further back, the question to the viewer, the end card."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import *

L = narration(9)
assert len(L) == 6, [l['text'] for l in L]
# shot 1: the first three lines over the raised wards; the question appears with the third
A = L[:3]
at, end = timeline(A)
D1 = round(end + 0.8, 2)
f = lambda s: round(min(1, s / D1), 4)
shot1 = {'duration': D1, 'from': {**RAISED, 'zoom': 10.9, 'bearing': 25}, 'to': {**RAISED, 'zoom': 10.6, 'bearing': -15},
         'ease': 'smooth', 'lines': line_specs(A, at), 'overlays': [
    {**CELLS, 'legend': False, 'show': ALL},
    {'type': 'chapter', 'text': 'みなさんの家から歩いて5分に、コンビニは何軒？', 'show': [f(at[2][0] - 0.2), 1]}]}
# shot 2: thanks, subscribe and like, ideas in the comments
B = L[3:]
at, end = timeline(B)
D2 = round(end + 1.5, 2)
g = lambda s: round(min(1, s / D2), 4)
shot2 = {'duration': D2, 'from': {**RAISED, 'zoom': 10.6, 'bearing': -15}, 'to': {**RAISED, 'zoom': 10.5, 'bearing': -25},
         'tint': 0.6, 'vfxIn': {'type': 'crossfade', 'duration': 0.6}, 'lines': line_specs(B, at), 'overlays': [
    {**CELLS, 'legend': False, 'show': ALL},
    {'type': 'chapter', 'kicker': 'ご視聴ありがとうございました', 'text': 'チャンネル登録と高評価', 'show': [g(at[1][0] - 0.2), g(at[2][0] - 0.3)]},
    {'type': 'chapter', 'kicker': 'コメント欄へ', 'text': 'こんな地理の調査もしてほしい', 'show': [g(at[2][0]), 1]}]}
write(9, [shot1, shot2])
