import os
import sqlite3
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))

from build_weekly import build_weekly, post
from export_weekly import connect, export, export_weekly, issue_dates, select_run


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
            self.assertEqual(build_weekly(run_id=389), Path(tmp) / 'output' / f'{key}-run389')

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


class SnapshotTests(unittest.TestCase):
    def test_standalone_snapshots_are_read_only(self):
        with TemporaryDirectory() as tmp, patch.dict(os.environ, {'ANIHEAT_DATA_DIR': tmp}):
            for name in ('anime.db', 'heat.db'):
                db = sqlite3.connect(Path(tmp) / name)
                with db:
                    db.execute('CREATE TABLE ' + ('anime' if name == 'anime.db' else 'ranking_run') + '(id)')
                db.close()
            db = connect('anime.db')
            try:
                for table in ('anime', 'ranking_run'):
                    self.assertEqual(db.execute(f'SELECT count(*) FROM {table}').fetchone()[0], 0)
                    with self.assertRaisesRegex(sqlite3.OperationalError, 'readonly'):
                        db.execute(f'INSERT INTO {table} VALUES (1)')
            finally:
                db.close()


class HistoryTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        db = self.db = sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.row_factory = sqlite3.Row
        db.executescript("""
            CREATE TABLE ranking_run(run_id, period_key, season, as_of, status,
                                     period_type, is_current, algorithm_version);
            INSERT INTO ranking_run VALUES
                (1,'2026-W49','2026-10','2026-12-03','frozen','weekly',0,'heat-v2'),
                (2,'2026-W50','2026-10','2026-12-10','published','weekly',0,'heat-v3'),
                (3,'2026-W50','2026-10','2026-12-10','published','weekly',0,'heat-v4'),
                (4,'2026-W51','2026-10','2026-12-16','published','weekly',0,'heat-v4'),
                (5,'2026-W51','2026-10','2026-12-17','published','weekly',1,'heat-v4'),
                (6,'2026-W52','2026-10','2026-12-24','draft','weekly',0,'heat-v4'),
                (7,'2026-10','2026-10','2026-12-25','published','seasonal',1,'heat-v4');
            CREATE TABLE anime(anime_id, name_cn, name_jp);
            INSERT INTO anime VALUES(101,'中文','JP'),(102,'','日本語');
            CREATE TABLE ranking_entry(run_id, entity_type, entity_id, anime_id, char_id,
                                       title, rank, score);
            INSERT INTO ranking_entry VALUES
                (3,'anime','101',101,NULL,'中文',2,80),
                (3,'anime','103',101,NULL,'其他',1,200),
                (5,'anime','101',101,NULL,'中文',1,100),
                (5,'anime','102',102,NULL,'日本語',2,50),
                (5,'char_f','201',101,201,'甲',1,100),
                (5,'char_m','202',102,202,'乙',1,50);
            CREATE TABLE cover_asset(anime_id, content_type, data);
            INSERT INTO cover_asset VALUES
                (101,'image/jpeg',x'01'),(102,'image/webp',x'02'),(-201,'image/png',x'03');
        """)

    def test_previous_published_week_excludes_same_week_reruns(self):
        run, prev = select_run(self.db)
        self.assertEqual((run['run_id'], prev['run_id']), (5, 3))
        run, prev = select_run(self.db, '2026-W50')
        self.assertEqual((run['run_id'], prev['run_id']), (3, 1))
        run, prev = select_run(self.db, run_id=2)
        self.assertEqual((run['run_id'], prev['run_id']), (2, 1))
        self.assertIsNone(select_run(self.db, '2026-W49')[1])

    def test_bad_selectors_and_draft(self):
        for selector in [dict(week='2026-W52'), dict(run_id=6), dict(run_id=7),
                         dict(run_id=2, week='2026-W50')]:
            with self.subTest(selector=selector), self.assertRaises(ValueError):
                select_run(self.db, **selector)
        self.db.execute("UPDATE ranking_run SET period_key='2026-W50' WHERE run_id=5")
        with self.assertRaisesRegex(ValueError, 'Inconsistent'):
            select_run(self.db)

    def test_beijing_iso_week_across_new_year(self):
        self.db.execute("""INSERT INTO ranking_run VALUES
            (8,'2027-W01','2027-01','2027-01-03T18:00:00Z','published','weekly',1,'heat-v4')""")
        run, _ = select_run(self.db)
        self.assertEqual(issue_dates(run)['window_end'], '2027-01-03')

    def test_trend_provenance_and_cover_fallback(self):
        result = export(self.db, self.db, self.root)
        self.assertEqual(result['meta']['previous_run_id'], 3)
        self.assertEqual(result['meta']['previous_period_key'], '2026-W50')
        first, second = result['anime_top10']
        self.assertEqual((first['rank_delta'], first['score_change_pct']), (1, 25.0))
        self.assertTrue(second['is_new'])
        self.assertEqual(result['female_top10'][0]['cover_file'], 'weekly/covers/char201.png')
        self.assertEqual(result['male_top10'][0]['cover_file'], 'weekly/covers/anime102.webp')
        self.assertEqual(result['male_top10'][0]['anime_title'], '日本語')

    def test_broken_join_and_rank_gap(self):
        for change in ['anime_id=999', 'rank=11']:
            with self.subTest(change=change):
                self.db.execute(f"UPDATE ranking_entry SET {change} WHERE run_id=5 AND rank=1 AND entity_type='anime'")
                with self.assertRaisesRegex(ValueError, 'Invalid anime entry'):
                    export(self.db, self.db, self.root)
                self.db.rollback()

    def test_missing_cover_keeps_previous_export(self):
        self.db.execute('DELETE FROM cover_asset WHERE anime_id=102')
        week = self.root / 'weekly'
        (week / 'covers').mkdir(parents=True)
        (week / 'report.json').write_bytes(b'old')
        (week / 'covers/previous.png').write_bytes(b'old')
        with (patch('export_weekly.RENDERER', self.root), patch('export_weekly.WEEK', week),
              patch('export_weekly.connect', return_value=self.db),
              self.assertRaisesRegex(ValueError, 'Missing cover')):
            export_weekly()
        self.assertEqual((week / 'report.json').read_bytes(), b'old')
        self.assertEqual((week / 'covers/previous.png').read_bytes(), b'old')
        self.assertFalse((week / 'covers/anime101.jpg').exists())

    def test_locked_manifest_keeps_previous_covers(self):
        week = self.root / 'weekly'
        (week / 'covers').mkdir(parents=True)
        (week / 'report.json').write_bytes(b'old')
        (week / 'covers/previous.png').write_bytes(b'old')
        original_replace = Path.replace

        def replace(src, dst):
            if dst == week / 'report.json':
                raise PermissionError('locked')
            return original_replace(src, dst)

        with (patch('export_weekly.RENDERER', self.root), patch('export_weekly.WEEK', week),
              patch('export_weekly.connect', return_value=self.db),
              patch.object(Path, 'replace', replace), self.assertRaises(PermissionError)):
            export_weekly()
        self.assertEqual((week / 'report.json').read_bytes(), b'old')
        self.assertEqual((week / 'covers/previous.png').read_bytes(), b'old')
