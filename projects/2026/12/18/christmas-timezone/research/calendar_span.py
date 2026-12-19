"""Civil dates at zone.tab locations. Read the table and TZif from the same tree."""
from datetime import datetime, timedelta, timezone
from functools import cache
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path('/usr/share/zoneinfo')
KEYS = sorted(line.split()[2] for line in (ROOT / 'zone.tab').read_text().splitlines()
              if line and not line.startswith('#'))


@cache
def zone(key):
    with (ROOT / key).open('rb') as data:
        return ZoneInfo.from_file(data, key=key)


JST = zone('Asia/Tokyo')


def span(year, keys=KEYS):
    intervals = []
    for key in keys:
        start, end = (datetime(year, 12, day, tzinfo=zone(key)).astimezone(JST)
                      for day in (25, 26))
        if end - start != timedelta(days=1):
            raise ValueError(f'Check day length for {key} in {year}')
        intervals.append((start, end, key))
    intervals.sort()
    left = right = intervals[0][0]
    for start, end, key in intervals:
        if start > right:
            raise ValueError(f'Gap before {key}')
        right = max(right, end)
    return left, right, [k for a, _, k in intervals if a == left], [
        k for _, b, k in intervals if b == right]


def dates(stamp):
    return sorted({stamp.astimezone(zone(k)).day for k in KEYS})


if __name__ == '__main__':
    print((ROOT / 'tzdata.zi').read_text().splitlines()[0], len(KEYS), 'locations')
    for year in [1994, 1995, 2026]:
        a, b, first, last = span(year)
        print(year, a, b, b - a, first, last)
    for keys in [KEYS + ['Etc/GMT+12'], [k for k in KEYS if k != 'Pacific/Kiritimati']]:
        a, b, first, last = span(2026, keys)
        print('sensitivity', b - a, first, last)
    trio = ['Pacific/Pago_Pago', 'Asia/Tokyo', 'Pacific/Kiritimati']
    for hour, minute in [(18, 59), (19, 0), (19, 59), (20, 0)]:
        t = datetime(2026, 12, 25, hour, minute, tzinfo=JST)
        print(dates(t), *(t.astimezone(zone(k)).isoformat() for k in trio))
    switch = datetime(1994, 12, 31, 10, tzinfo=timezone.utc)
    for k in ['Pacific/Kiritimati', 'Pacific/Tarawa', 'Pacific/Kanton']:
        print(k, (switch - timedelta(seconds=1)).astimezone(zone(k)), switch.astimezone(zone(k)))
