import {AbsoluteFill, Audio, spring, staticFile, useCurrentFrame} from 'remotion';
import report from '../../public/weekly/report.json';
import {anime, groups, digits, line, num, pad, Pic, type Person} from '../theme';
import {WeeklyPoster} from '../WeeklyPoster';
import {AccentLine, Beam, Night, Wave} from './Neon';

const chapters = [
  {items: anime, title: '番剧热度榜', color: '#b8a1ff'},
  {items: groups[1], title: '女角色热度榜', color: '#ff92bb'},
  {items: groups[0], title: '男角色热度榜', color: '#87dfed'},
];
const starts = [0, 165, 390, 555, 780, 945, 1170, 1410];
const wipeFrames = 14;
const progress = (t: number) => Math.min(1, Math.max(0, t));
function smooth(t: number) {
  const x = progress(t);
  return x * x * (3 - 2 * x);
}
function diagonal(t: number, skew: number) {
  const x = (100 + skew) * t;
  return t >= 1 ? undefined : `polygon(0 0, ${x}% 0, ${x - skew}% 100%, 0 100%)`;
}

const medals = ['#ffdb82', '#c8dcff', '#f5a97a'];
const font = 'Arial, "Microsoft YaHei", sans-serif';
const mono = {...digits, fontFamily: 'Consolas, monospace'};
type Entry = typeof anime[number] | Person;

// Measure the browser's actual CJK and Latin line breaks once per label.
const sizes = new Map<string, number>();
function label(text: string, width: number, height: number, max: number, clamp = 2) {
  const key = JSON.stringify([text, width, height, max, clamp]);
  const style = {width, fontFamily: font, fontWeight: 700, lineHeight: 1.24,
    overflowWrap: 'anywhere', display: '-webkit-box', WebkitLineClamp: clamp,
    WebkitBoxOrient: 'vertical', overflow: 'hidden'} as const;
  let size = sizes.get(key);
  if (size === undefined) {
    const probe = document.createElement('div');
    Object.assign(probe.style, {width: width + 'px', fontFamily: font, fontWeight: '700',
      lineHeight: '1.24', overflowWrap: 'anywhere', position: 'absolute',
      visibility: 'hidden', whiteSpace: 'normal'});
    probe.textContent = text;
    document.body.appendChild(probe);
    let low = 18, high = max;
    while (low < high) {
      const mid = Math.ceil((low + high) / 2);
      probe.style.fontSize = mid + 'px';
      if (probe.getBoundingClientRect().height <= height && probe.scrollWidth <= width + 1) low = mid;
      else high = mid - 1;
    }
    probe.remove();
    size = low;
    sizes.set(key, size);
  }
  return <div style={{...style, fontSize: size, maxHeight: height}}>{text}</div>;
}

function Art({item, w, h, zoom}: {item: Entry; w: number; h: number; zoom: number}) {
  return <div style={{position: 'relative', width: w, height: h, flexShrink: 0, overflow: 'hidden', background: '#0b0d20'}}>
    <Pic item={item} w={w} h={h} style={{display: 'block', width: '100%', height: '100%',
      objectFit: 'cover', objectPosition: '50% 24%', transformOrigin: '50% 24%',
      transform: `scale(${1 + 0.05 * zoom})`}}/>
    <AbsoluteFill style={{background: 'linear-gradient(125deg, #ffffff0b, transparent 48%)'}}/>
  </div>;
}

function Card({item, color, age, duration}: {item: Entry; color: string; age: number; duration: number}) {
  const {rank, score} = item;
  const top = rank <= 3;
  const small = rank >= 8;
  const accent = medals[rank - 1] ?? color;
  const name = 'name' in item ? item.name : item.title_cn;
  const series = 'anime_title' in item ? item.anime_title : '';
  const value = num(score);
  const delay = top ? [7, 2, 5][rank - 1] : (rank - 4) * 2;
  const local = age - delay;
  // Ease into the spring while the diagonal mask is opening.
  const travel = 1 - spring({frame: 26 * progress(local / 26) ** 1.45, fps: 30, durationInFrames: 26,
    config: {damping: 19, stiffness: 155, mass: 1}});
  const side = rank === 2 ? 1 : -1;
  const pose = !top ? `rotateX(${16 * travel}deg) translateY(${56 * travel}px)`
    : rank === 1 ? `translateZ(${-180 * travel}px) rotateX(${10 * travel}deg)`
    : `rotateY(${side * 18 * travel}deg) translateX(${-side * 90 * travel}px)`;
  const zoom = smooth((local - 26) / (duration - delay - 26));
  const roll = progress(local / (30 * 0.85));
  const current = num(score * (1 - 0.4 * (1 - roll) ** 3));
  const reveal = smooth((local - 2) / 16);
  const mark = <span style={{...digits, fontStyle: 'italic', lineHeight: 1,
    position: 'relative', transform: `translateY(${(1 - reveal) * 20}px)`,
    clipPath: diagonal(reveal, 24),
    fontSize: top ? 126 : small ? 44 : 68, color: 'rgba(8,10,24,0.22)',
    WebkitTextStroke: `${top ? 3 : small ? 1.8 : 2.4}px ${accent}`,
    filter: 'drop-shadow(0 2px 6px rgba(0,0,0,0.85))'}}>{pad(rank)}
    <span style={{position: 'absolute', inset: 0, WebkitTextStrokeColor: '#fff4cf',
      maskImage: 'linear-gradient(110deg, transparent 38%, #000b 50%, transparent 62%)',
      maskSize: '320% 100%', maskPosition: `${100 - 100 * smooth((local - 10) / (top ? 38 : 16))}% 0`}}>{pad(rank)}</span>
  </span>;
  const points = (width: number, max: number) => <div style={{...mono, color: accent, whiteSpace: 'pre',
    lineHeight: 1.1, fontSize: Math.min(max, Math.floor(width / (0.61 * value.length)))}}>{current.padStart(value.length)}</div>;

  const width = small ? 324 : 495;
  const textWidth = width - 32;
  return <article style={{display: 'flex', flexDirection: top ? 'row' : 'column',
    position: 'relative', opacity: smooth(local / 9),
    transform: local >= 26 ? undefined : `perspective(1500px) ${pose}`,
    borderRadius: 24, overflow: 'hidden', boxShadow: `0 0 0 1px ${accent}60, 0 10px 24px #02041866,
      0 0 26px ${accent}${rank === 1 ? '29' : '0d'}`,
    background: `linear-gradient(150deg, ${accent}20, transparent 75%), #13162b`}}>
    {top ? <>
      <Art zoom={zoom} item={item} w={466} h={642}/>
      <div style={{width: 462, margin: '36px 40px 48px', display: 'flex', flexDirection: 'column'}}>
        <div style={{...line, justifyContent: 'flex-end'}}>{mark}</div>
        <div style={{...line, flex: 1, flexDirection: 'column', alignItems: 'flex-start', justifyContent: 'center'}}>
          {label(name, 462, series ? 160 : 256, 76)}
          {series && <div style={{color: '#c3cade'}}>{label(series, 462, 96, 36)}</div>}
        </div>
        <div style={{...line, color: '#bcc2d9', fontSize: 26, letterSpacing: 4, marginBottom: 10}}>
          热度<AccentLine frame={age} color={accent}/>
        </div>
        {points(462, 88)}
      </div>
    </> : <>
      <div style={{position: 'relative', width, height: small ? 488 : 720}}>
        <Art zoom={zoom} item={item} w={width} h={small ? 488 : 720}/>
        <div style={{position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column',
          justifyContent: 'space-between', padding: small ? 14 : 18, boxSizing: 'border-box',
          background: 'linear-gradient(transparent 44%, #080a188c 68%, #080a18eb 94%)'}}>
          <div style={{display: 'flex', justifyContent: 'flex-end'}}>{mark}</div>
          <div style={{textShadow: '0 2px 10px #060814'}}>
            <div style={{marginBottom: small ? 4 : 6}}>
              {label(name, textWidth, series ? (small ? 36 : 50) : (small ? 68 : 92), small ? 27 : 40)}
              {series && <div style={{color: '#d4daf0', marginTop: 2}}>{label(series, textWidth, small ? 38 : 48, small ? 18 : 24)}</div>}
            </div>
            {points(textWidth, small ? 36 : 56)}
          </div>
        </div>
      </div>
    </>}
    {rank === 1 && <Beam frame={age}/>}
  </article>;
}

function Board({page, frame}: {page: number; frame: number}) {
  const {items, title, color} = chapters[Math.floor(page / 2)];
  const age = frame - starts[page];
  const duration = starts[page + 1] - starts[page];
  const titleReveal = smooth(age / 18);
  const top = page % 2 === 0;
  const rows = top ? [[0], [1], [2]] : [[3, 4], [5, 6], [7, 8, 9]];
  return <AbsoluteFill style={{fontFamily: font, fontWeight: 700, color: '#f7f8ff'}}>
    <Night frame={frame} color={color}/>
    <AbsoluteFill style={{padding: '0 36px', boxSizing: 'border-box'}}>
      <header style={{position: 'relative', height: top ? 222 : 188, display: 'flex', flexDirection: 'column',
        justifyContent: 'center', gap: top ? 12 : 6, lineHeight: top ? undefined : 1.15}}>
        <div style={{...line, fontSize: 26, letterSpacing: 1, color: '#c5cbe1'}}>
          <span style={{...digits, fontSize: 34, fontStyle: 'italic', color}}>ANIHEAT</span>
          B站一周新番
          <span style={{marginLeft: 'auto'}}>{report.meta.season_week_label}　{report.meta.display_date_range}</span>
        </div>
        <div style={{...line, justifyContent: 'space-between', fontSize: 78, letterSpacing: 2,
          clipPath: diagonal(titleReveal, 8), transform: `translateX(${(titleReveal - 1) * 26}px)`}}>
          {title}
          <span style={{...digits, fontStyle: 'italic', fontSize: 63, paddingRight: 8, color}}>
            {top ? 'TOP 3' : 'TOP 4–10'}
          </span>
        </div>
        <div style={{...line, position: 'absolute', bottom: top ? 15 : 10, width: '100%', gap: 9}}>
          <AccentLine frame={frame} color={color}/>
          {[0, 1, 2].map(i => <div key={i} style={{width: 14, height: 7,
            transform: 'skewX(-32deg)', background: color, opacity: 1 - i * 0.26}}/>)}
        </div>
      </header>
      <main style={{flex: top ? undefined : 1, display: 'flex', flexDirection: 'column',
        justifyContent: top ? undefined : 'center', gap: top ? 22 : 20}}>
        {rows.map(row => <div key={row[0]} style={{display: 'flex', gap: 18}}>
          {row.map(i => items[i] && <Card age={age} duration={duration} key={i} item={items[i]} color={color}/>)}
        </div>)}
      </main>
      <footer style={{marginTop: top ? 10 : 8, lineHeight: top ? undefined : '30px'}}>
        <Wave frame={frame} page={page} color={color}/>
        <div style={{...line, ...mono, color: '#b1b9d3', fontSize: 24, letterSpacing: 1}}>
          <span style={{color}}>aniheat.dev</span>
          {starts.map((start, i) => <div key={start} style={{height: 4, flex: 1,
            background: i === page ? color : '#ffffff30'}}/>)}
          AVE MUJICA / KiLLKiSS
        </div>
      </footer>
    </AbsoluteFill>
  </AbsoluteFill>;
}

function Outro({frame}: {frame: number}) {
  const depth = 1 - smooth((frame - starts[7]) / 26);
  const neon = {
    background: 'linear-gradient(105deg, #ff74bd, #ffc3ed 38%, #a5efff 68%, #50eaff)',
    WebkitBackgroundClip: 'text', color: 'transparent',
    filter: 'drop-shadow(-5px 0 16px #ff58ae45) drop-shadow(6px 0 18px #54ebff38)',
  };
  return <AbsoluteFill style={{fontFamily: font, fontWeight: 700, color: '#fff',
    alignItems: 'center', justifyContent: 'center'}}>
    <Night frame={frame} color="#c09aff"/>
    <div style={{position: 'relative', width: 948, padding: '92px 0', borderRadius: 48,
      display: 'flex', flexDirection: 'column', alignItems: 'center', whiteSpace: 'nowrap',
      background: 'linear-gradient(128deg, #ff8bcf17, transparent 42%, #61dcff12), #11152bd9',
      backdropFilter: 'blur(18px)', boxShadow: '0 36px 100px #03041799, inset 0 1px 50px #ccdaff0d',
      transform: depth === 0 ? undefined :
        `perspective(2200px) translateZ(${-240 * depth}px) rotateX(${9 * depth}deg) translateY(${44 * depth}px)`}}>
      <Beam frame={frame}/>
      <div style={{...digits, ...neon, fontSize: 108, fontStyle: 'italic', letterSpacing: 5,
        padding: '0 18px', lineHeight: 1.2}}>ANIHEAT</div>
      <div style={{...mono, marginTop: 14, fontSize: 30, letterSpacing: 3, color: '#ced5ef'}}>
        {report.meta.season_week_label} · {report.meta.display_date_range}
      </div>
      <div style={{...line, width: 660, margin: '66px 0', opacity: 0.7}}>
        <AccentLine frame={frame} color="#ff76bd"/>
        <div style={{width: 10, height: 10, background: '#ffdf9f', transform: 'rotate(45deg)'}}/>
        <AccentLine frame={frame} color="#64eaff"/>
      </div>
      <div style={{fontSize: 54, letterSpacing: 3}}>完整榜单和热度明细</div>
      <div style={{...line, gap: 24, marginTop: 34}}>
        <span style={{fontSize: 34, color: '#dfe6ff'}}>访问</span>
        <span style={{...mono, ...neon, fontSize: 62}}>https://aniheat.dev</span>
      </div>
      <div style={{marginTop: 84, fontSize: 26, letterSpacing: 2, color: '#b6c0dc'}}>
        基于B站动画区投稿视频综合计算
      </div>
    </div>
    <div style={{position: 'absolute', bottom: 132}}>
      <Wave frame={frame} page={7} color="#ff92bb"/>
    </div>
  </AbsoluteFill>;
}

export function WeeklyVideo() {
  const frame = useCurrentFrame();
  const page = starts.filter(start => frame >= start).length - 1;
  const mix = page === 0 ? 1 : smooth((frame - starts[page]) / wipeFrames);
  const posterDepth = 1 - mix;
  return <AbsoluteFill style={{overflow: 'hidden', background: '#080a18'}}>
    <Audio src={staticFile('audio/killkiss_50s.mp3')}/>
    {mix < 1 && <AbsoluteFill style={{
      transform: `scale(${1 - 0.05 * mix})`, filter: `brightness(${1 - 0.25 * mix})`,
    }}>
      {page === 7 ? <WeeklyPoster/> : <Board page={page - 1} frame={frame}/>}
    </AbsoluteFill>}
    <AbsoluteFill style={{clipPath: diagonal(mix, 38)}}>
      {page === 7 ? <Outro frame={frame}/> : page === 6 ? <AbsoluteFill style={{transform: posterDepth === 0 ? undefined :
        `perspective(3200px) scale(${1 + 0.05 * posterDepth}) rotateX(${6 * posterDepth}deg)`}}>
        <WeeklyPoster/>
      </AbsoluteFill> : <Board page={page} frame={frame}/>}
    </AbsoluteFill>
  </AbsoluteFill>;
}
