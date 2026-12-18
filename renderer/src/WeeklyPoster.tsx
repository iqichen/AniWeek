import {anime, groups, accents, cyan, pink, violet, panel, grid, Poster, Heading,
  Avatar, Bio, Meter, cut, digits, line, num, pad, Pic, type Person} from './theme';

const mono = {...digits, fontFamily:'Consolas, monospace'};
const badge = {...mono, fontSize:24, fontStyle:'italic', padding:'4px 12px',
  borderRadius:8, color:'#090e22', alignSelf:'flex-start'};
const overlay = {position:'absolute', inset:0, display:'flex', flexDirection:'column',
  justifyContent:'space-between', padding:16,
  background:'linear-gradient(transparent 35%,#080a1866 55%,#080a18ed 83%,#080a18)'} as const;

function Trend({item}:{item:{rank_delta:number|null; score_change_pct:number|null; is_new:boolean|null}}) {
  const {rank_delta:r, score_change_pct:pct} = item;
  if (!item.is_new && r == null && pct == null) return null;
  const rank = r == null ? '' : r === 0 ? '—' : (r>0?'↑':'↓')+Math.abs(r);
  const change = pct == null ? '' : ' '+(pct>0?'+':'')+pct.toFixed(1)+'%';
  const color = (pct ?? r ?? 0)<0 ? pink : cyan;
  return <span style={{...mono,whiteSpace:'nowrap',fontSize:16,color,
    borderRadius:6,padding:'3px 6px',background:'#101426ee'}}>
    {item.is_new?'NEW':rank+change}
  </span>;
}

function Characters({index}:{index:number}) {
  const color = accents[index];
  const group: Person[] = groups[index];
  return <section style={{...panel,height:625}}>
    <Heading index={index}/>
    <div style={{...grid(3,16),margin:'0 18px'}}>
      {group.slice(0,3).map(p=><div key={p.rank} style={{position:'relative',height:320,
        borderRadius:16,overflow:'hidden',boxShadow:'0 0 0 1px '+color+'66'}}>
        <Pic item={p} w={308} h={320} style={{width:'100%',objectPosition:'50% 35%'}}/>
        <div style={{...overlay,padding:12,background:"linear-gradient(transparent 45%,#080a1899 65%,#080a18f5 91%)"}}>
          <span style={{...badge,background:color,boxShadow:'0 0 18px '+color+'66'}}>{pad(p.rank)}</span>
          <div style={{textShadow:'0 2px 6px #070817'}}>
            <div style={{...cut,fontSize:32,lineHeight:1.3}}>{p.name}</div>
            <div style={{...cut,fontSize:18,fontWeight:500,color:'#c6cee0',lineHeight:1.6}}>{p.anime_title}</div>
            <div style={{...mono,fontSize:35,color}}>{num(p.score)}</div>
          </div>
        </div>
      </div>)}
    </div>
    <div style={{...grid(7),margin:'22px 12px 0',textAlign:'center'}}>
      {group.slice(3).map(p=><div key={p.rank} style={{padding:'0 5px'}}>
        <div style={{position:'relative',width:88,height:88,margin:'6px auto 0'}}>
          <Avatar p={p} size={88} color={color}/>
          <span style={{...mono,position:'absolute',top:-4,left:-9,fontSize:19,lineHeight:'24px',
            width:38,borderRadius:14,color,background:'#0b0e21',border:'2px solid #060818',
            boxShadow:'inset 0 0 0 1px '+color}}>{pad(p.rank)}</span>
        </div>
        <div style={{marginTop:8}}><Bio p={p} color={color} size={21} small={16}/></div>
      </div>)}
    </div>
  </section>;
}

export function WeeklyPoster() {
  return <Poster accent={pink} title={<>B站一周新番<span style={{color:pink}}>热度榜</span></>}>
    <div style={{...grid(3,20),height:345}}>
      {anime.slice(0,3).map((a,i)=>{
        const color = [pink,cyan,violet][i];
        return <div key={a.rank} style={{position:'relative',borderRadius:22,overflow:'hidden',
          boxShadow:'0 0 0 '+(i?2:3)+'px '+color+',0 0 30px '+color+(i?'38':'88')}}>
          <Pic item={a} w={316} h={345} style={{width:'100%'}}/>
          <div style={overlay}>
            <div style={{...line,alignItems:'flex-start',justifyContent:'space-between'}}>
              <span style={{...badge,background:i?color:'#ffdd83'}}>{pad(a.rank)}</span>
              <Trend item={a}/>
            </div>
            <div style={{textShadow:'0 2px 6px #080a18'}}>
              <div style={{fontSize:a.title_cn.length>24?25:28,lineHeight:1.22,display:'-webkit-box',
                WebkitLineClamp:2,WebkitBoxOrient:'vertical',overflow:'hidden'}}>{a.title_cn}</div>
              <div style={{...mono,fontSize:44,color,marginTop:5}}>{num(a.score)}</div>
            </div>
          </div>
        </div>
      })}
    </div>
    <div style={{...panel,height:405,padding:'10px 22px'}}>
      {anime.slice(3).map(a=><div key={a.rank} style={{...line,height:55,borderBottom:a.rank<10?'1px solid #ffffff12':''}}>
        <span style={{...digits,color:violet,width:40,fontSize:26,fontStyle:'italic'}}>{pad(a.rank)}</span>
        <Pic item={a} w={40} h={40} r={8}/>
        <div style={{...cut,flex:1,fontSize:23}}>{a.title_cn}</div>
        <div style={{width:180}}><Meter score={a.score} color={cyan}/></div>
        <Trend item={a}/>
        <span style={{...mono,width:150,textAlign:'right',fontSize:26}}>{num(a.score)}</span>
      </div>)}
    </div>
    <Characters index={1}/>
    <Characters index={0}/>
  </Poster>;
}
