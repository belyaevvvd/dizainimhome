const {chromium}=require('playwright'),fs=require('fs');const F=require('path').join(__dirname,'../../static/fonts/');
const ff=['cyrillic','latin'].map(x=>`@font-face{font-family:I;font-weight:800;src:url(data:font/woff2;base64,${fs.readFileSync(F+`inter-${x}-800.woff2`).toString('base64')});${x=='latin'?'unicode-range:U+0000-00FF,U+2000-206F':'unicode-range:U+0400-045F'}}`).join('');
// node verstka.js spec.json: {"title":"Строка|Строка","rows":["222222 111111",">333333 444444"],"dir":"папка вырезок","out":"папка"}
const S=JSON.parse(fs.readFileSync(process.argv[2]));const P={o:[S.title,...S.rows]};const pic=f=>`${S.dir}/${f}.png`;
(async()=>{const b=await chromium.launch();const jobs=[];for(const n in P)for(const v of ['k','b'])jobs.push([n,v]);
await Promise.all([0].map(async()=>{const p=await b.newPage();let j;while(j=jobs.shift()){const [n,v]=j,H=v=='k'?1000:1250,[t,...rows]=P[n];
const q=await b.newPage({viewport:{width:1000,height:H},deviceScaleFactor:v=='k'?.96:.9});
await q.setContent(`<style>${ff}*{margin:0}body{background:#fff;overflow:hidden;width:1000px;height:${H}px;position:relative}img{position:absolute}h1{position:absolute;font:800 118px/.97 I;letter-spacing:-.05em;color:#111;white-space:nowrap;left:60px}</style>`+rows.map((r,k)=>r.split(' ').map(g=>[g.replace(/[<>]/,''),(g.match(/[<>]/)||[''])[0]]).map(([f,e])=>`<img data-r=${k} data-e='${e}' src="data:image/png;base64,${fs.readFileSync(pic(f)).toString('base64')}">`).join('')).join('')+`<h1>${t.replace('|','<br>')}</h1>`);
await q.evaluate(async H=>{await document.fonts.ready;const h=document.querySelector('h1');let s=118;while(h.offsetWidth>880)h.style.fontSize=--s+'px';
 const th=h.offsetHeight,top=Math.round((H-th)/2)-6;h.style.top=top+'px';
 const im=[...document.images];await Promise.all(im.map(i=>i.decode()));
 let used=false;const tr=60+h.offsetWidth;
 [0,1].forEach(k=>{const a=im.filter(i=>i.dataset.r==k),N=a.length-1,y0=k?top+th+22:-30,y1=k?H+30:top-16,Hm=y1-y0,g=24;
  const r=a.map(i=>i.naturalWidth/i.naturalHeight);
  // крайние: широкие уходят за поле, узкие стоят целиком, < и > ставят вплотную к краю
  const L=a[0].dataset.e=='<'?-6:r[0]>1.1?-45:26,R=a[N].dataset.e=='>'?1006:r[N]>1.1?1045:974,W=R-L;
  const cap=r.map(()=>Hm);
  // узкая вещь справа может встать рядом с надписью
  const room=985-tr-44;if(!used&&r[N]<.75&&room>110){const tall=Math.min(Hm+th*.95,room/r[N]);if(tall>Hm*1.12){cap[N]=tall;used=true}}
  let lo=10,hi=4000;const wd=m=>r.map((q,i)=>Math.min(Math.sqrt(q)*m,cap[i]*q*(cap[i]>Hm||q>1.4?1:.97)));
  for(let n=0;n<40;n++){const m=(lo+hi)/2;if(wd(m).reduce((s,x)=>s+x,0)+g*N>W)hi=m;else lo=m}
  const ws=wd(lo),hs=ws.map((w,i)=>w/r[i]),free=(W-ws.reduce((s,x)=>s+x,0))/N;let x=L;
  a.forEach((i,n)=>{i.style.width=ws[n]+'px';i.style.left=x+'px';
   i.style.top=(hs[n]>Hm?(k?y1-hs[n]-30:y0+30):y0+(Hm-hs[n])*(k?.45:.55))+'px';x+=ws[n]+free})})},H);
await q.screenshot({path:`${S.out}/${v}.png`});await q.close()}await p.close()}));await b.close()})()
