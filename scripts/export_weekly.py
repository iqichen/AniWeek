"""Export a published AniHeat issue, defaulting to the latest run."""
import argparse
from contextlib import closing
from datetime import date, timedelta
import json
import os
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
RENDERER = ROOT / 'renderer'
PUBLIC = RENDERER / 'public'
WEEK = PUBLIC / 'weekly'


def connect(name):
    directory = os.getenv('ANIHEAT_DATA_DIR') or ROOT.parent / 'AniHeat' / 'data'
    path = Path(directory).expanduser().resolve() / name
    wal = Path(str(path) + '-wal')
    # Avoid creating SQLite sidecars on a quiescent database.
    options = '?mode=ro'
    if not wal.exists() or not wal.stat().st_size:
        options += '&immutable=1'
    db = sqlite3.connect(path.as_uri() + options, uri=True)
    db.row_factory = sqlite3.Row
    db.execute('BEGIN')
    return db


def cover(images, staging, anime_id, char_id=None):
    for key in ([-char_id, anime_id] if char_id else [anime_id]):
        row = images.execute('SELECT content_type,data FROM cover_asset WHERE anime_id=?',
                             (key,)).fetchone()
        if not row or not row['data']:
            continue
        data = row['data']
        ext = {'image/jpeg': 'jpg', 'image/png': 'png', 'image/webp': 'webp'}.get(row['content_type'])
        if not ext:
            continue
        prefix = 'char' if key < 0 else 'anime'
        filename = f'{prefix}{abs(key)}.{ext}'
        (staging / filename).write_bytes(data)
        return f'weekly/covers/{filename}'
    raise ValueError('Missing cover for anime {}'.format(anime_id))


def issue_dates(run):
    d = date.fromisoformat(run['as_of'][:10])
    cur_mon = d - timedelta(days=d.weekday())
    week_start = cur_mon - timedelta(days=7)
    week_end = cur_mon - timedelta(days=1)

    first = date.fromisoformat(run['season'] + '-01')
    first_monday = first + timedelta(days=-first.weekday() % 7)
    if week_start < first_monday:
        first = date(first.year - 1, 10, 1) if first.month == 1 else first.replace(month=first.month - 3)
        first_monday = first + timedelta(days=-first.weekday() % 7)
    season = first.strftime('%Y-%m')
    season_week = (week_start - first_monday).days // 7 + 1
    label = f'W{season_week:02d}'
    return dict(window_start=week_start.isoformat(),
                window_end=week_end.isoformat(),
                season=season, footer_issue=f'{season} {label}',
                season_week=season_week, season_week_label=label,
                season_label=f'{first.month}月番',
                display_date_range=f'{week_start:%m.%d} — {week_end:%m.%d}')


def select_run(db, week=None):
    runs = db.execute("""SELECT run_id,period_key,season,as_of
        FROM ranking_run WHERE period_type='weekly' AND status='published'
        AND is_current=1 ORDER BY as_of DESC,run_id DESC""").fetchall()
    run = next((r for r in runs if week is None or r['period_key'] == week), None)
    if not run:
        raise ValueError(f'No published weekly ranking for {week or "latest"}')
    prev = next((r for r in runs if r['as_of'] < run['as_of'] and r['period_key'] < run['period_key']), None)
    return run, prev


def export(db, images, staging, week=None):
    run, prev = select_run(db, week)
    rid = run['run_id']
    report = {'meta': dict(period_key=run['period_key'], **issue_dates(run))}
    fields = {'anime': 'anime_top10', 'char_m': 'male_top10', 'char_f': 'female_top10'}
    for kind, field in fields.items():
        items = report[field] = []
        rows = db.execute("""SELECT e.rank,e.title,e.score,
            e.anime_id,e.char_id,a.name_cn,a.name_jp,p.rank AS old_rank,p.score AS old_score
            FROM ranking_entry e JOIN anime a ON a.anime_id=e.anime_id
            LEFT JOIN ranking_entry p ON p.run_id=? AND p.entity_type=e.entity_type
                AND p.entity_id=e.entity_id
            WHERE e.run_id=? AND e.entity_type=? ORDER BY e.rank LIMIT 10""",
            (prev['run_id'] if prev and kind == 'anime' else None, rid, kind))
        for r in rows:
            item = dict(rank=r['rank'], score=round(r['score']),
                        cover_file=cover(images, staging, r['anime_id'], r['char_id']))
            if kind == 'anime':
                rank, score = r['old_rank'], r['old_score']
                item.update(
                    title_cn=r['title'],
                    rank_delta=rank - r['rank'] if rank is not None else None,
                    score_change_pct=round((r['score'] / score - 1) * 100, 2) if score else None,
                    is_new=prev is not None and rank is None,
                )
            else:
                item.update(name=r['title'], anime_title=r['name_cn'] or r['name_jp'])
            items.append(item)
    if not report['anime_top10']:
        raise ValueError(f'No anime entries for {run["period_key"]}')
    return report


def export_weekly(week=None):
    covers = WEEK / 'covers'
    covers.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=RENDERER) as tmp:
        staging = Path(tmp)
        with closing(connect('anime.db')) as db, closing(connect('covers.db')) as images:
            report = export(db, images, staging, week)
        for old in covers.iterdir():
            if old.is_file() and not (staging / old.name).exists():
                old.unlink()
        for image in staging.iterdir():
            image.replace(covers / image.name)
        manifest = staging / 'report.json'
        manifest.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        manifest.replace(WEEK / 'report.json')
    return report


def parse_week():
    parser = argparse.ArgumentParser()
    parser.add_argument('--week', help='Published period key, e.g. 2026-W51')
    return parser.parse_args().week


if __name__ == '__main__':
    print(export_weekly(parse_week())['meta']['period_key'])
