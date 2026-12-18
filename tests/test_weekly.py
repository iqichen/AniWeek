import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))

from build_weekly import post
from export_weekly import issue_dates


class WeeklyTests(unittest.TestCase):
    def test_complete_week(self):
        for day in ('2026-12-14', '2026-12-17', '2026-12-20'):
            meta = issue_dates({'as_of': day, 'season': '2026-10'})
            self.assertEqual(meta['window_start'], '2026-12-07')
            self.assertEqual(meta['window_end'], '2026-12-13')
            self.assertEqual(meta['season_week_label'], 'W10')

    def test_first_monday(self):
        meta = issue_dates({'as_of': '2027-01-11', 'season': '2027-01'})
        self.assertEqual(meta['season'], '2027-01')
        self.assertEqual(meta['season_week'], 1)

    def test_previous_season(self):
        for day, previous in [('2026-04-06', '2026-01'), ('2026-07-06', '2026-04'),
                              ('2026-10-05', '2026-07'), ('2027-01-04', '2026-10')]:
            with self.subTest(day=day):
                meta = issue_dates({'as_of': day, 'season': day[:7]})
                self.assertEqual(meta['season'], previous)
                self.assertEqual(meta['season_week'], 13)
                self.assertEqual(meta['season_week_label'], 'W13')
                self.assertEqual(meta['season_label'], f'{int(previous[-2:])}月番')
                self.assertEqual(meta['footer_issue'], f'{previous} W13')
                if day == '2027-01-04':
                    self.assertEqual(meta['window_start'], '2026-12-28')
                    self.assertEqual(meta['window_end'], '2027-01-03')

    def test_character_limit(self):
        people = [dict(rank=i, name=f'角色{i}', anime_title='番剧', score=i)
                  for i in range(1, 11)]
        meta = issue_dates(dict(as_of='2026-12-17', season='2026-10'))
        text = post(dict(meta=meta, anime_top10=[], male_top10=people, female_top10=people))
        self.assertEqual(text.count('角色5《'), 2)
        self.assertNotIn('角色6《', text)
