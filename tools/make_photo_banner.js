// Photoreal banner (owner's style, 25 Dec 2026): AI kitchen/shop scene + REAL pack + original logo + script headline + WhatsApp bar.
// Usage: node tools/make_photo_banner.js config.json out.jpg      Output 1080x1350 JPEG.
// Config: bg (scene image path), line1, line2, tagline, pack or packs[1-3] (chakki-atta|tandoori-atta|maida|sooji-rava|besan),
//   bgScale(1) bgX(50) bgY(100) %, packH(500) packBottom(1050) packX(540 = centre), headTop(228) headSize(auto), badge ("50 kg bulk pack", optional)
const fs=require('fs'),path=require('path'),{chromium}=require('playwright');
const R=path.join(__dirname,'..'),c=JSON.parse(fs.readFileSync(process.argv[2])),out=process.argv[3];
const uri=(f,t)=>`data:${t};base64,${fs.readFileSync(f).toString('base64')}`;
const mime=f=>({'.webp':'image/webp','.png':'image/png'}[path.extname(f).toLowerCase()]||'image/jpeg');
const esc=s=>String(s||'').replace(/&/g,'&amp;').replace(/</g,'&lt;');
const packs=(c.packs||[c.pack]).map(p=>uri(path.join(R,'packs',`mamta-bhoj-${p}.png`),'image/png'));
const font=(n,f,w)=>`@font-face{font-family:${n};font-weight:${w};src:url(${uri(path.join(R,'fonts',f),'font/woff2')})}`;
const H=c.packH||500,B=c.packBottom||1050,s=c.bgScale||1;
const html=`<style>${font('K','Kaushan.woff2',400)}${font('M','Montserrat600.woff2',600)}${font('M','Montserrat800.woff2',800)}
*{margin:0;box-sizing:border-box}body{width:1080px;height:1350px;position:relative;overflow:hidden;background:#3a1a08}
.bg{position:absolute;inset:0;background:url(${uri(c.bg,mime(c.bg))}) ${c.bgX??50}% ${c.bgY??100}%/cover;transform:scale(${s});transform-origin:${c.bgX??50}% ${c.bgY??100}%;filter:saturate(1.12) sepia(.1)}
.v{position:absolute;inset:0;background:radial-gradient(ellipse 620px 400px at 540px 330px,rgba(255,246,222,.86),rgba(255,240,205,.5) 55%,transparent 100%),linear-gradient(to top,rgba(50,20,4,.9),rgba(60,24,5,.35) 12%,transparent 24%),radial-gradient(ellipse at 50% 50%,transparent 62%,rgba(70,30,5,.42))}
.logo{position:absolute;top:30px;left:405px;width:270px;filter:drop-shadow(0 6px 12px rgba(60,25,0,.4))}
.h{position:absolute;top:${c.headTop||228}px;left:0;width:1080px;text-align:center;font-family:K;line-height:1.12;white-space:nowrap}
.h div{width:max-content;margin:0 auto;padding:0 24px;-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 0 1px #fff3cf) drop-shadow(0 3px 2px rgba(80,35,0,.35))}
.l1{background-image:linear-gradient(#8a1f14,#4d0d08)}.l2{background-image:linear-gradient(#c98a1c,#7a4206)}
.t{font:600 23px M;letter-spacing:4px;color:#4a2208;text-transform:uppercase;margin-top:12px}
.p{position:absolute;left:${c.packX||540}px;top:${B-H}px;height:${H}px;transform:translateX(-50%);display:flex}
.p img{height:100%;position:relative;filter:drop-shadow(0 14px 14px rgba(50,22,0,.5))}.p img+img{margin-left:-${Math.round(H*.18)}px}
.sh{position:absolute;left:${(c.packX||540)-H*.5*(packs.length>1?1+.6*(packs.length-1):1)}px;width:${H*(packs.length>1?1+.6*(packs.length-1):1)}px;top:${B-26}px;height:46px;background:radial-gradient(closest-side,rgba(40,16,0,.65),transparent)}
.b{position:absolute;left:40px;top:${B-H+60}px;width:190px;height:190px;border-radius:50%;background:radial-gradient(#8a1f14,#4d0d08);border:6px solid #e0b04a;color:#ffe9b8;font:800 32px/1.15 M;display:flex;align-items:center;justify-content:center;text-align:center;padding:14px;box-shadow:0 8px 18px rgba(50,20,0,.5)}
.w{position:absolute;left:150px;right:150px;bottom:34px;height:96px;border-radius:48px;border:3px solid #dba941;background:linear-gradient(#5a2a0e,#35150a);display:flex;align-items:center;justify-content:center;gap:18px;color:#fff4d8;font:600 33px M;box-shadow:0 6px 18px rgba(0,0,0,.45)}
.w b{font:800 41px M;color:#fff}.w svg{width:62px}
.n{position:absolute;bottom:8px;width:100%;text-align:center;font:600 13px M;color:rgba(255,240,210,.75)}</style>
<div class=bg></div><div class=v></div><img class=logo src="${uri(path.join(R,'assets/logo.png'),'image/png')}">
<div class=h><div class=l1>${esc(c.line1)}</div><div class=l2>${esc(c.line2)}</div><p class=t>${esc(c.tagline)}</p></div>
<div class=sh></div><div class=p>${packs.map((p,i)=>`<img style="z-index:${9-i}" src="${p}">`).join('')}</div>${c.badge?`<div class=b>${esc(c.badge)}</div>`:''}
<div class=w><svg viewBox="0 0 24 24"><circle cx=12 cy=12 r=12 fill="#25b84c"/><path fill="#fff" d="M8.2 5.5c.5-.2 1 0 1.200.5l.8 1.800c.2.4.1.900-.2 1.200l-.9.9c.8 1.700 2.200 3.100 3.900 3.900l.9-.9c.3-.3.8-.4 1.200-.2l1.800.8c.5.2.7.7.5 1.200l-.5 1.700c-.2.6-.7 1-1.300 1C10.300 17.400 5.900 13 5.900 7.700c0-.6.4-1.100 1-1.300z"/></svg>WhatsApp: <b>+91 79053 77971</b></div>
<div class=n>Creative visualisation · Serving suggestion</div>`;
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1350}});await p.setContent(html);
await p.evaluate(async fixed=>{await document.fonts.ready;const f=(q,max)=>{const e=document.querySelector(q);let z=max;do e.style.fontSize=z+'px';while(e.offsetWidth>960&&(z-=2)>40)};f('.l1',fixed||104);f('.l2',fixed||118);const t=document.querySelector('.t').getBoundingClientRect().bottom+16,k=document.querySelector('.p'),b=k.getBoundingClientRect().bottom;if(b-k.offsetHeight<t){k.style.top=t+'px';k.style.height=(b-t)+'px'}},c.headSize||0);
await p.screenshot({path:out,type:'jpeg',quality:93});await b.close();console.log('saved',out)})();
