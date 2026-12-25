"""python3 check.py [原表の保存先]。引数省略時は配布元から取得。"""
from pathlib import Path
from io import BytesIO
import sys
from urllib.request import urlopen
import openpyxl
import pandas as pd


def source(name, url):
    if len(sys.argv) > 1:
        return BytesIO((Path(sys.argv[1]) / name).read_bytes())
    with urlopen(url, timeout=45) as r:
        return BytesIO(r.read())


def rank(number, column, label):
    name = f'rank{number}.xlsx'
    data = source(name, 'https://www.stat.go.jp/data/kakei/zuhyou/' + name)
    a = list(openpyxl.load_workbook(data, read_only=True, data_only=True).active.values)
    assert '2023' in a[0][0] and '2025' in a[0][0], '対象期間の変更'
    assert a[2][column] == label
    rows = [(r[column + 1], r[column]) for r in a[5:]]
    assert len(rows) == len(set(city for _, city in rows)) == 52
    assert all(isinstance(x, (int, float)) for x, _ in rows)
    rows.sort(reverse=True)
    print(name, label, a[3][column].strip('-'), rows[:2], rows[-1])
    return rows


ice = rank('09', 31, 'ｱｲｽｸﾘｰﾑ･ｼｬｰﾍﾞｯﾄ')
assert ice[0] == (14409, '福島市') and ice[-1] == (9755, '那覇市')
print('01', ice[0][0] - ice[-1][0])
bus = rank('14', 17, 'バス代')
assert bus[0] == (8801, '長崎市') and bus[-1] == (916, '和歌山市')
print('02', round(bus[0][0] / bus[-1][0], 1))
assert rank('14', 21, 'ガソリン')[0] == (107406, '鳥取市')
assert rank('14', 23, 'ガソリン')[0] == (650.75, '津市')
assert rank('14', 25, '映画・演劇等入場料')[:2] == [(13699, '東京都区部'), (11026, '相模原市')]
assert rank('13', 27, '喫茶代')[-1] == (4626, '青森市')
assert rank('11', 25, 'コーヒー飲料')[0] == (7545, '青森市')
assert rank('14', 1, '電気代')[:2] == [(215694, '福井市'), (203653, '富山市')]
assert rank('14', 3, '電気代')[:2] == [(7565.968, '福井市'), (6977.9, '富山市')]

data = source('jma.html', 'https://www.data.jma.go.jp/stats/en/normal/normal.html')
assert b'1991' in data.getvalue() and b'2020' in data.getvalue()
_, hi, lo, rain, _, sun = [t.set_index('Station') for t in pd.read_html(data)]
assert hi.loc[['Osaka','Naha'], 'Aug'].tolist() == [33.7,31.8]
assert lo.loc[['Osaka','Naha'], 'Aug'].tolist() == [25.8,26.8]
print('07', *(round(t.at['Osaka','Aug'] - t.at['Naha','Aug'],1) for t in [hi, lo]))
delta = (sun.loc['Naha'] - sun.loc['Sapporo']).round(1)
assert delta[['May','Jul','Annual']].tolist() == [-62.2,59.0,9.1]
print('08', delta[['May','Jul','Annual']].tolist())
months = rain.loc['Tokyo'].drop('Annual').sort_values(ascending=False)
assert months.index[:2].tolist() == ['Oct','Sep']
assert months[['Oct','Sep','Jun']].tolist() == [234.8,224.9,167.8]
print('09', months.to_dict())
assert sun.loc[['Tokyo','Niigata'],['Jan','Aug']].values.tolist() == [[192.6,174.2],[56.4,205.2]]
print('10', round(192.6/56.4,2), round(205.2-174.2,1))
