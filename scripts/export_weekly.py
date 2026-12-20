"""Export a published AniHeat issue, defaulting to the latest run."""
import argparse
from contextlib import closing
from datetime import date, datetime, timedelta, timezone
import json
import os
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
RENDERER = ROOT / 'renderer'
PUBLIC = RENDERER / 'public'
WEEK = PUBLIC / 'weekly'
BEIJING = timezone(timedelta(hours=8))


def connect(name):
    directory = os.getenv('ANIHEAT_DATA_DIR')
    if directory:
        # Standalone snapshots do not require the workspace's anidb package.
        path = Path(directory).expanduser().resolve() / name
        db = sqlite3.connect(path.as_uri() + '?mode=ro', uri=True)
        try:
            if name == 'anime.db' and not db.execute('PRAGMA table_info(ranking_run)').fetchone():
                heat = path.with_name('heat.db').as_uri() + '?mode=ro'
                db.execute('ATTACH ? AS heat', (heat,))
        except sqlite3.Error:
            db.close()
            raise
    else:
        try:
            import anidb
        except ModuleNotFoundError as exc:
            raise RuntimeError('Set ANIHEAT_DATA_DIR to your snapshot directory or install the AniDB workspace package.') from exc
        db = anidb.connect(anidb.CATALOG.parent / name, heat=name == 'anime.db')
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


def snapshot_date(run):
    stamp = datetime.fromisoformat(run['as_of'].replace('Z', '+00:00'))
    return (stamp.astimezone(BEIJING) if stamp.tzinfo else stamp).date()


def issue_dates(run):
    snapshot = snapshot_date(run)
    week_start = snapshot - timedelta(days=7)
    week_end = snapshot - timedelta(days=1)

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


def published_runs(db):
    # AniHeat's is_current is per season, not per ISO week. Keep the full history.
    return db.execute("""SELECT run_id,period_key,season,as_of,algorithm_version
        FROM ranking_run WHERE period_type='weekly' AND status IN ('published','frozen')
        ORDER BY julianday(as_of) DESC,run_id DESC""")


def select_run(db, week=None, *, run_id=None):
    if week is not None and run_id is not None:
        raise ValueError('Select either week or run_id')
    runs = published_runs(db)
    run = next((r for r in runs if (week is None or r['period_key'] == week)
                and (run_id is None or r['run_id'] == run_id)), None)
    if not run:
        label = f'run {run_id}' if run_id is not None else week or 'latest'
        raise ValueError(f'No published weekly ranking for {label}')
    year, number, _ = snapshot_date(run).isocalendar()
    if run['period_key'] != f'{year:04d}-W{number:02d}':
        raise ValueError(f'Inconsistent weekly period key for run {run["run_id"]}')
    # Same-week reruns do not constitute a new issue.
    prev = next((r for r in runs if r['period_key'] < run['period_key']), None)
    return run, prev


def export(db, images, staging, week=None, *, run_id=None):
    run, prev = select_run(db, week, run_id=run_id)
    rid = run['run_id']
    report = {'meta': dict(period_key=run['period_key'], run_id=rid, as_of=run['as_of'],
                           algorithm_version=run['algorithm_version'],
                           previous_period_key=prev['period_key'] if prev else None,
                           previous_run_id=prev['run_id'] if prev else None, **issue_dates(run))}
    fields = {'anime': 'anime_top10', 'char_m': 'male_top10', 'char_f': 'female_top10'}
    for kind, field in fields.items():
        items = report[field] = []
        rows = db.execute("""SELECT e.rank,e.title,e.score,
            a.anime_id,e.char_id,a.name_cn,a.name_jp,p.rank AS old_rank,p.score AS old_score
            FROM ranking_entry e LEFT JOIN anime a ON a.anime_id=e.anime_id
            LEFT JOIN ranking_entry p ON p.run_id=? AND p.entity_type=e.entity_type
                AND p.entity_id=e.entity_id
            WHERE e.run_id=? AND e.entity_type=? ORDER BY e.rank LIMIT 10""",
            (prev['run_id'] if prev and kind == 'anime' else None, rid, kind))
        for r in rows:
            if r['rank'] != len(items) + 1 or not r['anime_id'] or not r['title'].strip():
                raise ValueError(f'Invalid {kind} entry at rank {r["rank"]} in run {rid}')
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


def export_weekly(week=None, *, run_id=None):
    covers = WEEK / 'covers'
    covers.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=RENDERER) as tmp:
        staging = Path(tmp)
        with closing(connect('anime.db')) as db, closing(connect('covers.db')) as images:
            report = export(db, images, staging, week, run_id=run_id)
        assets = list(staging.iterdir())
        manifest = staging / 'report.json'
        manifest.write_text(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + '\n',
                            encoding='utf-8')
        # Keep the old report's files addressable until the new manifest is installed.
        for image in assets:
            image.replace(covers / image.name)
        manifest.replace(WEEK / 'report.json')
        current = {image.name for image in assets}
        for old in covers.iterdir():
            if old.is_file() and old.name not in current:
                old.unlink()
    return report


def add_selector(parser):
    selector = parser.add_mutually_exclusive_group()
    selector.add_argument('--week', help='Latest published run in a week, e.g. 2026-W51')
    selector.add_argument('--run-id', type=int, help='Exact published weekly run')
    return selector


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    add_selector(parser).add_argument('--list-runs', action='store_true', help='List available snapshots')
    args = parser.parse_args()
    try:
        if args.list_runs:
            with closing(connect('anime.db')) as db:
                for row in published_runs(db):
                    print(row['run_id'], row['period_key'], row['as_of'], row['algorithm_version'])
        else:
            print(export_weekly(args.week, run_id=args.run_id)['meta']['period_key'])
    except (OSError, ValueError, sqlite3.Error) as exc:
        parser.exit(1, f'Error: {exc}\n')
