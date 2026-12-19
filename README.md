# AniWeek V2.0

从 AniHeat 已发布周榜生成 1080 × 2320 静态海报、4:3 和 16:9 封面及 B 站投稿文案。加上 `--video` 可同时生成与海报同尺寸的满图竖屏短视频（50 秒、30 fps、H.264 + AAC）。

## 快速开始

准备 Python 3.10+、Node.js 22+ 和 npm。在仓库根目录运行以下命令，默认构建最新一期。可追加 `--week 2026-W51` 选择已发布的期号。

```sh
npm ci --prefix renderer
python scripts/build_weekly.py
```

默认只读访问 `../AniHeat/data/` 中的 `anime.db` 和 `covers.db`。可用环境变量 `ANIHEAT_DATA_DIR` 指向同一时间的数据快照。首次渲染可能需要下载浏览器。复现定稿请保持 Chrome 和字体（Arial、Microsoft YaHei、Consolas）一致。

## 准备本地 BGM 并生成视频

将 FFmpeg 加入 PATH，把有权使用的音源放到 `music/去无聊前奏版.mp3`。首次使用或换曲时准备音频，之后只需运行第二条命令。

```sh
python scripts/prepare_audio.py
python scripts/build_weekly.py --video
```

音频脚本默认从头截取 50 秒，目标响度为 −21 LUFS，无淡入淡出。可用 `--input`、`--duration`、`--lufs` 覆盖默认值。视频时间轴固定为 1500 帧，制作成片请使用至少 50 秒的音源并保持默认时长。

脚本覆盖本地 MP3，并按 30 fps 提取能量、低频、高频和节拍包络。定稿 MP3 和已有包络的校验值均匹配时复用原包络。换曲或 FFmpeg 版本变化可能导致包络重算，复现定稿请保留仓库中的原版 JSON。音源和生成的音频均由 Git 忽略。

## 目录与检查

- `scripts/` 包含数据导出、音频准备和周报构建脚本，只依赖 Python 标准库及外部命令。
- `renderer/public/weekly/` 存放导出的 `report.json` 和封面，每次导出会清理旧封面。
- `renderer/public/audio/killkiss_50s.mp3` 是视频使用的本地音轨。
- `renderer/src/` 包含海报和共享样式，`video/` 包含视频组件和 `killkiss_env.json`。
- `output/<期号>/` 包含海报 `aniheat_<期号>_weekly.png`、封面 `aniheat_<期号>_cover_4x3.png` 和 `aniheat_<期号>_cover_16x9.png`、文案 `bilibili_post.md` 及可选的 `aniheat_<期号>_weekly.mp4`。请串行构建，同一期会覆盖对应文件。

已有周报数据时，可用 `npm run render:cover --prefix renderer` 单独渲染 4:3 封面，用 `npm run render:cover:wide --prefix renderer` 渲染 16:9 封面。两张图分别保存到 `renderer/out/WeeklyCover_4x3.png` 和 `renderer/out/WeeklyCover_16x9.png`。

已有周报数据和音频时，可用 `npm run render:video --prefix renderer` 单独渲染到 `renderer/out/WeeklyVideo.mp4`。类型检查需要先导出周报数据。

```sh
python -m unittest discover -s tests
python scripts/export_weekly.py
npm run typecheck --prefix renderer
```
