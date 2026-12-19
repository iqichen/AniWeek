import {AbsoluteFill} from 'remotion';
import {meta} from '../public/weekly/report.json';
import {anime, cyan, digits, line, muted, Pic, pink} from './theme';
import {Night} from './video/Neon';

export function WeeklyCover({aspect}: {aspect: '4x3' | '16x9'}) {
  const wide = aspect === '16x9';
  const width = wide ? 512 : 476;
  const height = wide ? 690 : 674;
  const gap = 6;
  const inset = wide ? (1920 - 3 * width - 2 * gap) / 2 : 0;

  return <AbsoluteFill style={{background: '#080a18', color: '#f8f9ff',
    fontFamily: 'Arial, "Microsoft YaHei", sans-serif', fontWeight: 700, whiteSpace: 'nowrap'}}>
    <Night frame={0} color={cyan}/>
    <AbsoluteFill style={{background: `radial-gradient(70% 38% at 72% 100%, ${pink}35, transparent)`}}/>
    {wide && <AbsoluteFill style={{background: `radial-gradient(22% 52% at 0% 40%, ${cyan}1c, transparent),
      radial-gradient(22% 52% at 100% 55%, ${pink}20, transparent)`}}/>}
    <header style={{...line, position: 'relative', height: 108, marginInline: wide ? inset : 52,
      fontSize: 44, fontStyle: 'italic', fontWeight: 900, letterSpacing: 2}}>
      <span style={{color: cyan}}>ANIHEAT</span>
      <span style={{color: cyan}}>///</span> {meta.season_week_label}
      <span style={{...digits, marginLeft: 'auto', color: muted, fontSize: 32, fontStyle: 'normal'}}>
        {meta.display_date_range}
      </span>
    </header>
    <div style={{...line, position: 'relative', justifyContent: 'center', gap, marginInline: inset}}>
      {wide && <div style={{position: 'absolute', inset: -7, border: '1px solid #b5eaff40',
        maskImage: 'linear-gradient(black 70%, transparent 96%)'}}/>}
      {anime.slice(0, 3).reverse().map(item => (
        <Pic key={item.rank} item={item} w={width} h={height}
          style={{objectPosition: wide ? '50% 18%' : '50% 24%'}}/>
      ))}
      <AbsoluteFill style={{
        background: 'linear-gradient(transparent 56%, #080a1855 74%, #080a18 100%)',
      }}/>
    </div>
    <footer style={{...line, position: 'absolute', left: wide ? inset : 64, right: inset,
      top: 702, flexDirection: 'column-reverse', alignItems: 'flex-start'}}>
      <div style={{fontSize: 162, lineHeight: 1.15, letterSpacing: 4,
        WebkitTextStroke: '3px currentColor', textShadow: '0 6px 18px #050619'}}>
        B站第一<span style={{color: '#ffdb82'}}>竟然是她</span>
      </div>
      <div style={{fontSize: 46, lineHeight: '68px', letterSpacing: 2, padding: '0 34px',
        borderRadius: 40, background: '#10162cef', boxShadow: 'inset 0 0 0 2px #54ebff66'}}>
        一周新番 · 女榜 · 男榜{' '}
        <span style={{...digits, color: cyan, fontStyle: 'italic'}}>TOP 10</span>
      </div>
    </footer>
  </AbsoluteFill>;
}
