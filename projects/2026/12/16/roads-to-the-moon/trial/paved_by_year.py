"""Japan's road lengths by year from the MLIT road statistics, against the distance to the Moon.

Reads table 1-1 (paved, excluding light paving) and table 1-2 (paved, including light paving) of
道路統計年報 2025 「道路の現況」:
  https://www.mlit.go.jp/road/ir/ir-data/tokei-nen/2025/xlsx/d_genkyou01-1.xlsx
  https://www.mlit.go.jp/road/ir/ir-data/tokei-nen/2025/xlsx/d_genkyou01-2.xlsx
Older rows are in km, recent rows in metres although the header says km; a row whose general
roads exceed 1e7 is taken as metres. One row (H17(初)) mixes the two: general roads in km, the rest in
metres; any other cell over 2e6 (no Japanese road class is that long in km) is taken as metres too. Years are S (Showa), H (Heisei), R (Reiwa); (初) is the start of the fiscal year.

Usage: uv run --no-project --with openpyxl python paved_by_year.py <table1-1.xlsx> <table1-2.xlsx> [out.csv]
"""
import sys

import openpyxl

MOON_KM = 384_400


def num(v):
    return float(v) if isinstance(v, (int, float)) else None


def year_label(v, prev):
    """('S28', 28) style label; the table writes only the number after the first year of an era."""
    s = str(v).strip().translate(str.maketrans('０１２３４５６７８９（）', '0123456789()'))
    era = prev[0] if prev else 'S'
    for name, code in (('昭和', 'S'), ('平成', 'H'), ('令和', 'R')):
        if s.startswith(name):
            era, s = code, s[len(name):]
    s = s.replace('元', '1')
    digits = ''.join(ch for ch in s if ch.isdigit())
    if not digits:  # the row of 平成元 carries only （初）
        s, digits = '1' + s, '1'
    n = int(digits)
    if prev and era == prev[0] and n < prev[1]:
        era = {'S': 'H', 'H': 'R'}[era]
    return era + s, (era, n)


def rows(path):
    ws = openpyxl.load_workbook(path, data_only=True).active
    prev = None
    out = []
    for r in ws.iter_rows(values_only=True):
        if r[0] is None or not isinstance(r[26], (int, float)):
            continue
        label, prev = year_label(r[0], prev)
        scale = 1000 if r[26] > 1e7 else 1  # recent rows are in metres
        km = lambda v: None if v is None else v / (scale if scale > 1 or v <= 2e6 else 1000)
        express = km(num(r[1]) or 0.0)
        paved = km(num(r[28]))
        out.append((label, express, km(float(r[26])), paved))
    return out


def main(t11, t12, out=None):
    excl = rows(t11)
    incl = {y: paved for y, _, _, paved in rows(t12)}
    lines = ['year,expressway_km,general_roads_km,total_km,paved_excl_light_km,paved_incl_light_km,total_over_moon,paved_excl_over_moon,paved_incl_over_moon']
    for y, express, general, paved in excl:
        total = express + general
        pe = express + paved
        pi = express + incl[y] if incl.get(y) is not None else None
        lines.append(','.join([
            y, f'{express:.0f}', f'{general:.0f}', f'{total:.0f}', f'{pe:.0f}',
            '' if pi is None else f'{pi:.0f}',
            f'{total / MOON_KM:.3f}', f'{pe / MOON_KM:.3f}', '' if pi is None else f'{pi / MOON_KM:.3f}',
        ]))
    text = '\n'.join(lines) + '\n'
    if out:
        with open(out, 'w', encoding='utf-8') as f:
            f.write(text)
    print(text)


if __name__ == '__main__':
    main(*sys.argv[1:4])
