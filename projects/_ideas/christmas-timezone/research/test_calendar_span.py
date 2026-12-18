import unittest
from datetime import datetime

from calendar_span import ROOT, JST, span, dates, zone


class CalendarTest(unittest.TestCase):
    def test_years(self):
        for year, minute, length in [(1994, 15, 2925), (1995, 0, 2940), (2026, 0, 2940)]:
            start, end, first, last = span(year)
            self.assertEqual(start, datetime(year, 12, 24, 19, minute, tzinfo=JST))
            self.assertEqual(end, datetime(year, 12, 26, 20, tzinfo=JST))
            self.assertEqual((end - start).total_seconds(), length * 60)
            self.assertIn('Pacific/Pago_Pago', last)
            self.assertEqual(first, ['Pacific/Chatham' if year == 1994 else 'Pacific/Kiritimati'])

    def test_three_dates(self):
        for hour, minute, count in [(18, 59, 2), (19, 0, 3), (19, 59, 3), (20, 0, 2)]:
            stamp = datetime(2026, 12, 25, hour, minute, tzinfo=JST)
            self.assertEqual(len(dates(stamp)), count)

    def test_local_skip(self):
        stamp = datetime(1994, 12, 31, 19, tzinfo=JST)
        self.assertEqual(stamp.astimezone(zone('Pacific/Kiritimati')).isoformat(),
                         '1995-01-01T00:00:00+14:00')

    def test_alternative_tables(self):
        keys = [line.split()[2] for line in (ROOT / 'zone1970.tab').read_text().splitlines()
                if line and not line.startswith('#')]
        for year in (1994, 1995, 2026):
            self.assertEqual(span(year, keys)[:2], span(year)[:2])
        a, b, *_ = span(2026, keys + ['Etc/GMT+12'])
        self.assertEqual((b - a).total_seconds(), 50 * 3600)

    def test_old_window(self):
        for hour, minute, count in [(19, 14, 2), (19, 15, 3), (19, 59, 3), (20, 0, 2)]:
            stamp = datetime(1994, 12, 25, hour, minute, tzinfo=JST)
            self.assertEqual(len(dates(stamp)), count)
