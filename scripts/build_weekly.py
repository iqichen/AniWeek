"""Build a weekly poster, covers, Bilibili post and optional video."""
import argparse
import os
import shutil
import sqlite3
import subprocess

from export_weekly import RENDERER, ROOT, add_selector, export_weekly


def post(report):
    meta = report['meta']
    lines = [
        f"【AniHeat B站一周新番热度榜】{meta['season'][:4]}年{meta['season_label']} 第{meta['season_week']}周",
        f"统计周期 {meta['window_start']} — {meta['window_end']}",
        "", "🏆 本周番剧 TOP 3",
    ]
    for a in report['anime_top10'][:3]:
        lines.append(f"{a['rank']:02} 《{a['title_cn']}》 {a['score']:,} 热度")
    for gender, key in [('男', 'male_top10'), ('女', 'female_top10')]:
        if report[key]:
            lines.extend(["", f"{gender}角色热度 TOP 5"])
            for c in report[key][:5]:
                lines.append(f"{c['rank']:02} {c['name']}《{c['anime_title']}》 {c['score']:,} 热度")
    lines.extend(["", "你这周最想安利哪部番？来 https://aniheat.dev 看完整榜单！",
                  "", "#番剧# #新番# #动漫推荐# #AniHeat#", ""])
    return '\n'.join(lines)


def build_weekly(week=None, *, run_id=None, video=False):
    if video and not (RENDERER / 'public/audio/killkiss_50s.mp3').is_file():
        raise FileNotFoundError('Missing video BGM. Run python scripts/prepare_audio.py first.')
    npx = shutil.which('npx.cmd') if os.name == 'nt' else None
    npx = npx or shutil.which('npx')
    if not npx:
        raise RuntimeError('Install Node.js and npm to make npx available.')
    label = f'run {run_id}' if run_id is not None else week or 'latest published week'
    print(f'Exporting {label}...', flush=True)
    report = export_weekly(week, run_id=run_id)
    key = report['meta']['period_key']
    out = ROOT / 'output' / (key if run_id is None else f'{key}-run{run_id}')
    out.mkdir(parents=True, exist_ok=True)
    for composition, suffix in [
        ('WeeklyPoster', 'weekly'),
        ('WeeklyCover', 'cover_4x3'),
        ('WeeklyCoverWide', 'cover_16x9'),
    ]:
        png = out / f'aniheat_{key}_{suffix}.png'
        print(f'Rendering {composition} for {key}...', flush=True)
        subprocess.run(
            [npx, '--no-install', 'remotion', 'still', 'src/index.ts', composition,
             str(png), '--overwrite', '--log=error'],
            cwd=RENDERER, check=True,
        )
    (out / 'bilibili_post.md').write_text(post(report), encoding='utf-8')
    if video:
        print(f'Rendering WeeklyVideo for {key}...', flush=True)
        subprocess.run(
            [npx, '--no-install', 'remotion', 'render', 'src/index.ts', 'WeeklyVideo',
             str(out / f'aniheat_{key}_weekly.mp4'), '--codec=h264', '--audio-codec=aac',
             '--overwrite', '--log=error'],
            cwd=RENDERER, check=True,
        )
    return out


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    add_selector(parser)
    parser.add_argument('--video', action='store_true', help='Also render WeeklyVideo')
    args = parser.parse_args()
    try:
        print(f'Saved files to {build_weekly(args.week, run_id=args.run_id, video=args.video)}')
    except (OSError, RuntimeError, ValueError, sqlite3.Error, subprocess.CalledProcessError) as exc:
        parser.exit(1, f'Error: {exc}\n')
