import {AbsoluteFill, random} from 'remotion';
import env from './killkiss_env.json';

const embers = Array.from({length: 28}, (_, i) => ({
  x: random('x' + i) * 1080,
  y: random('y' + i) * 2400,
  size: 5 + random('size' + i) ** 2 * 34,
}));

const ticks = Array.from({length: 120}, (_, i) => {
  const angle = Math.PI * i / 60;
  const at = (r: number) => [r * Math.cos(angle), r * Math.sin(angle)].join(',');
  return `M${at(602)}L${at(i % 10 === 0 ? 574 : i % 5 === 0 ? 585 : 595)}`;
}).join('');

export function Night({frame, color}: {frame: number; color: string}) {
  const drift = Math.sin(frame / 160);
  return <AbsoluteFill style={{
    overflow: 'hidden',
    background: `radial-gradient(90% 46% at ${86 + drift * 10}% 5%, ${color}36, transparent),
      radial-gradient(90% 55% at 0% ${75 - drift * 12}%, ${color}24, transparent),
      linear-gradient(145deg, #10132a, #080a18 55%, #101326)`,
  }}>
    <div style={{position: 'absolute', inset: '-60% -120%',
      transform: 'perspective(2400px) rotateX(36deg) rotateZ(-12deg)',
      backgroundImage: 'linear-gradient(#adccff14 1px, transparent 1px),linear-gradient(90deg,#adccff14 1px,transparent 1px)',
      backgroundSize: '96px 96px', backgroundPosition: `0 ${frame * 0.18}px`}}/>
    <svg width={1080} height={2320} fill="none" stroke={color} opacity={0.26}>
      {[617, 1730].map((y, i) => <g key={y} transform={`translate(${i ? 603 : 477} ${y}) rotate(${frame * (i ? -0.08 : 0.1)})`}>
        <circle r={612}/>
        <circle r={563} strokeDasharray="152 18 5 18" strokeWidth={2}/>
        <path d={ticks} strokeWidth={2}/>
        <circle cx={612} r={6} fill={color}/>
      </g>)}
    </svg>
    {embers.map(({x, y, size}, i) => <div key={i} style={{
      position: 'absolute', left: x + 26 * Math.sin(frame / 97 + i),
      top: y - frame * (0.04 + size / 280), width: size, height: size,
      background: i % 2 ? color : '#c8edff', borderRadius: '50%',
      filter: `blur(${size * 0.32}px)`, opacity: 0.26 - size * 0.004,
    }}/>)}
  </AbsoluteFill>;
}

export function Beam({frame}: {frame: number}) {
  return <div style={{position: 'absolute', inset: 0, borderRadius: 'inherit', padding: 3,
    background: `conic-gradient(from ${frame * 1.25}deg, #ffda88, #fff0c4, #ff98c3, #a387ce99,
      #87e4ee, #ffda8899, #ffda88)`,
    mask: 'linear-gradient(black 0 0) content-box, linear-gradient(black 0 0)',
    maskComposite: 'exclude', pointerEvents: 'none'}}/>;
}

export function AccentLine({frame, color}: {frame: number; color: string}) {
  return <div style={{height: 3, flex: 1, borderRadius: 3,
    background: `linear-gradient(90deg, ${color}55, #ffe2a5, #f39cc8, #88e4ed, ${color}55)`,
    backgroundSize: '200% 100%', backgroundPosition: `${50 + 50 * Math.sin(frame / 65)}% 0`}}/>;
}

export function Wave({frame, page, color}: {frame: number; page: number; color: string}) {
  const samples = env.energy.slice(Math.max(0, frame - 14), frame + 1);
  const level = samples.reduce((sum, value) => sum + value, 0) / 15;
  const id = 'spectrum-' + page;
  return <svg width={1008} height={48} style={{display: 'block'}}>
    <defs>
      <linearGradient id={id} gradientUnits="userSpaceOnUse" x1="0" x2="1008">
        {['#86e6ee', color, '#ffc1df', color, '#86e6ee'].map((c, i) =>
          <stop key={i} offset={i / 4} stopColor={c}/>)}
      </linearGradient>
    </defs>
    {[0, 1].map(layer => {
      const bars = Array.from({length: 167}, (_, i) => {
        const x = Math.abs(i - 83) / 83;
        const pulse = Math.sin(x * 13 - frame / 18 + layer * 2) ** 2;
        const h = 1 + (1 - x * x) * (6 + 14 * level) * (0.3 + 0.7 * pulse);
        return `M${6 + i * 6},${24 - h}v${2 * h}`;
      });
      return <path key={layer} d={bars.join('')} stroke={`url(#${id})`} strokeLinecap="round"
        strokeWidth={layer ? 2 : 4} opacity={layer ? 0.68 : 0.24}/>;
    })}
  </svg>;
}
