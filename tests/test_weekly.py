import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))

from build_weekly import build_weekly, post
from export_weekly import issue_dates


class WeeklyTests(unittest.TestCase):
    def test_default_stills(self):
        key = '2026-W51'
        meta = issue_dates(dict(as_of='2026-12-17', season='2026-10'))
        meta['period_key'] = key
        report = dict(meta=meta, anime_top10=[], male_top10=[], female_top10=[])
        with (
            TemporaryDirectory() as tmp,
            patch('build_weekly.ROOT', Path(tmp)),
            patch('build_weekly.export_weekly', return_value=report),
            patch('build_weekly.shutil.which', return_value='npx'),
            patch('build_weekly.subprocess.run') as run,
        ):
            build_weekly(key)
            out = Path(tmp) / 'output' / key
            self.assertEqual([call.args[0][3:7] for call in run.call_args_list], [
                ['still', 'src/index.ts', 'WeeklyPoster', str(out / f'aniheat_{key}_weekly.png')],
                ['still', 'src/index.ts', 'WeeklyCover', str(out / f'aniheat_{key}_cover_4x3.png')],
                ['still', 'src/index.ts', 'WeeklyCoverWide', str(out / f'aniheat_{key}_cover_16x9.png')],
            ])

    def test_complete_week(self):
        for day, start, end, week in [
            ('2026-12-17', '2026-12-10', '2026-12-16', 'W10'),
            ('2026-12-19', '2026-12-12', '2026-12-18', 'W10'),
            ('2026-12-26', '2026-12-19', '2026-12-25', 'W11'),
            ('2027-01-02', '2026-12-26', '2027-01-01', 'W12'),
            ('2027-01-09', '2027-01-02', '2027-01-08', 'W13'),
        ]:
            with self.subTest(day=day):
                season = '2026-10' if day < '2027-01-01' else '2027-01'
                meta = issue_dates({'as_of': day, 'season': season})
                self.assertEqual(meta['window_start'], start)
                self.assertEqual(meta['window_end'], end)
                self.assertEqual(meta['display_date_range'], f'{start[5:]} — {end[5:]}'.replace('-', '.'))
                self.assertEqual(meta['season'], '2026-10')
                self.assertEqual(meta['season_week_label'], week)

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
