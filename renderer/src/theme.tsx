import {AbsoluteFill, Img, staticFile} from 'remotion';
import type {CSSProperties, ReactNode} from 'react';
import report from '../public/weekly/report.json';

const {meta} = report;
export const num=(x:number)=>Math.round(x).toLocaleString('en-US');
export const pad=(x:number)=>String(x).padStart(2,'0');
export const line:CSSProperties={display:'flex',alignItems:'center',gap:16};
export const cut:CSSProperties={minWidth:0,overflow:'hidden',whiteSpace:'nowrap',textOverflow:'ellipsis'};
export const digits:CSSProperties={fontFamily:'Arial, sans-serif',fontWeight:900,fontVariantNumeric:'tabular-nums'};
export function Pic({item,w,h,r=0,style}:{item:{cover_file:string},w:number,h:number,r?:number,style?:CSSProperties}){
 return <Img src={staticFile(item.cover_file)} style={{width:w,height:h,objectFit:'cover',objectPosition:'50% 32%',borderRadius:r,flexShrink:0,...style}}/>
}

export const anime = report.anime_top10;
export const groups = [report.male_top10, report.female_top10];
export type Person = typeof groups[number][number];
export const pink = '#ff58ae', cyan = '#54ebff', violet = '#ac91ff';
export const accents = [cyan, pink];
export const muted = '#aab3cc';
export const panel: CSSProperties = {
  background:'linear-gradient(120deg,#1c213be8,#101327ed)',
  borderRadius:26, boxShadow:'inset 0 0 0 1px #c2ccff24',
};
export const grid = (cols:number, gap=0):CSSProperties => ({
  display:'grid', gridTemplateColumns:'repeat('+cols+', minmax(0,1fr))', gap,
});
export function Poster({children, accent, title}:{children:ReactNode,accent:string,title:ReactNode}) {
  return <AbsoluteFill style={{
    padding:'30px 44px 0', justifyContent:'space-between',color:'#f8f9ff',
    background:`radial-gradient(85% 38% at 95% 0%,${accent}33,transparent),
      radial-gradient(75% 34% at 0% 53%,#24439355,transparent),
      radial-gradient(90% 32% at 90% 96%,#79155244,transparent),#080a18`,
    fontFamily:'Arial, Microsoft YaHei, sans-serif',fontSize:22,fontWeight:700,
  }}>
    <style>{'*{box-sizing:border-box}'}</style>
    <header style={{...line,height:108,justifyContent:'space-between'}}>
      <div>
        <div style={{...line,...digits,letterSpacing:3,fontSize:19}}>
          <span style={{color:accent,fontStyle:'italic',fontSize:26}}>ANIHEAT</span>
          <span style={{color:muted}}>// https://aniheat.dev</span>
        </div>
        <div style={{fontSize:58,lineHeight:'80px',letterSpacing:3,whiteSpace:'nowrap'}}>{title}</div>
      </div>
      <div style={{...digits,textAlign:'right'}}>
        <div style={{fontSize:60,fontStyle:'italic',paddingRight:6,whiteSpace:'nowrap'}}><span style={{color:accent}}>///</span> {meta.season_week_label}</div>
        <div style={{fontSize:22,letterSpacing:3,color:'#dce2f5'}}>{meta.display_date_range}</div>
      </div>
    </header>
    {children}
    <footer style={{...line,height:52,justifyContent:'center',gap:10,borderTop:'1px solid #ffffff32',color:muted,fontSize:20,whiteSpace:'nowrap'}}>
      <span>基于B站动画区投稿视频综合计算，完整榜单及明细见</span>
      <span style={{...digits,fontSize:22,color:accent,letterSpacing:0.5}}>https://aniheat.dev</span>
    </footer>
  </AbsoluteFill>
}
export function Heading({index}:{index:number}) {
  const color = accents[index];
  return <div style={{...line,height:76,fontSize:31,padding:'0 24px'}}>
    <span style={{...digits,color,fontStyle:'italic',textShadow:'0 0 16px '+color}}>///</span>
    {index?'女':'男'}角色热度榜
    <span style={{...digits,marginLeft:'auto',color,fontSize:19,letterSpacing:2}}>TOP 10</span>
  </div>
}
// 每周出图时可用 Pic 的 style.objectPosition 微调个别头像。
export function Avatar({p,size,color}:{p:Person,size:number,color:string}) {
  return <Pic item={p} w={size} h={size} r={size} style={{
    boxShadow:'0 0 0 2px '+color+',0 0 18px '+color+'33',
  }}/>
}
export function Bio({p,color,size=23,small=17}:{p:Person,color:string,size?:number,small?:number}) {
  return <>
    <div style={{...cut,fontSize:size,lineHeight:1.45}}>{p.name}</div>
    <div style={{...cut,fontSize:small,color:muted,fontWeight:500,lineHeight:1.5}}>{p.anime_title}</div>
    <div style={{...digits,color,fontSize:size,lineHeight:1.45}}>{num(p.score)}</div>
  </>
}
export function Meter({score,color}:{score:number,color:string}) {
  return <div style={{height:6,background:'#ffffff19',borderRadius:6}}>
    <div style={{height:'100%',borderRadius:6,width:100*score/Math.max(1,anime[0].score)+'%',
      background:'linear-gradient(90deg,#786aff,'+color+')',boxShadow:'0 0 10px '+color+'70'}}/>
  </div>
}

