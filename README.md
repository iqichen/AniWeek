# AniWeek

从 AniHeat 已发布的周榜生成 1080 × 2320 的 PNG 海报和 B 站投稿文案。Python 只用标准库，渲染由 Remotion 完成。

## 运行

准备 Python 3.10+、Node.js 22+ 和 npm。在仓库根目录首次执行 `npm ci --prefix renderer`，之后一条命令即可构建最新一期。

```sh
python scripts/build_weekly.py
```

可追加 `--week 2026-W51` 选择已发布的期号。Windows 可用 `py -3`，macOS 和 Linux 可用 `python3`。首次渲染可能需要下载浏览器。复现定稿需要相同的 Chrome 和字体（Arial、Microsoft YaHei、Consolas）。

默认从仓库相邻的 `../AniHeat/data` 只读打开 `anime.db` 和 `covers.db`。也可在运行前指定数据目录，建议使用同一时间的静态快照。

- PowerShell 用 `$env:ANIHEAT_DATA_DIR = 'D:\data\AniHeat'`
- Bash 用 `export ANIHEAT_DATA_DIR=/srv/aniheat/data`

## 目录和约定

- `scripts/export_weekly.py` 生成 `renderer/public/weekly/report.json` 及本期封面。该目录由脚本管理，每次导出会清除旧封面。
- `scripts/build_weekly.py` 串联导出、渲染和文案生成。请串行运行，同一期会覆盖原文件。
- `renderer/src/` 包含入口、唯一的 WeeklyPoster 静帧和共享样式组件。
- `output/<期号>/` 存放 `aniheat_<期号>_weekly.png` 和 `bilibili_post.md`。

期号取自源库。统计区间为 `as_of` 所在周之前的完整周一至周日。以源库 `season` 首月的第一个周一为 W01，跨季时若统计周早于该日起点，需核对源库季度。

## 检查

```sh
python -m unittest discover -s tests
python scripts/export_weekly.py
npm run typecheck --prefix renderer
```

类型检查依赖生成的 JSON，首次检出请先导出或构建。
