// B2B banner (owner's style, 25 Dec 2026): warehouse/bakery/kitchen scene + owner's REAL 50 kg bags + bold headline + Distributor Enquiry bar.
// Usage: node tools/make_b2b_banner.js config.json out.jpg     Output 1080x1350 JPEG.
// bags/*.png are NOT in this public repo: copy them from the private kit artifact into bags/ first.
// Config: bg, theme (blue|orange|red|brown), line1, line2, ribbon, sub, bags [1-3 of maida|atta|suji|rawa] (LAST one stands in front),
//   features [[title, small text] x0-4] (empty = bags centred), bagH(auto: shrinks to stay below the headline) bagBottom(1185), bgY(100)
const fs=require('fs'),path=require('path'),{chromium}=require('playwright');
const R=path.join(__dirname,'..'),c=JSON.parse(fs.readFileSync(process.argv[2])),out=process.argv[3];
const uri=(f,t)=>`data:${t};base64,${fs.readFileSync(f).toString('base64')}`,mime=f=>({'.webp':'image/webp','.png':'image/png'}[path.extname(f)]||'image/jpeg');
const esc=s=>String(s||'').replace(/&/g,'&amp;').replace(/</g,'&lt;');
const T={blue:{d:'#0a1f5c',m:'#1746b0',a:'#f0b73c',a2:'#c07a0c',w:'rgba(10,32,100,',dark:1},orange:{d:'#3b1408',m:'#e8650f',a:'#f58220',a2:'#cf5206',w:'rgba(255,244,226,'},
red:{d:'#4d0808',m:'#b5121b',a:'#c8141c',a2:'#8a0c10',w:'rgba(255,248,236,'},brown:{d:'#3b1a0c',m:'#6b2a18',a:'#c98a1c',a2:'#8a5408',w:'rgba(255,246,230,'}}[c.theme||'orange'];
const font=(n,f,w)=>`@font-face{font-family:${n};font-weight:${w};src:url(${uri(path.join(R,'fonts',f),'font/woff2')})}`;
const F=(c.features||[]).slice(0,4),n=c.bags.length,H=c.bagH||(F.length?640:n>2?600:640),B=c.bagBottom||1185,W=H*.658;
const area=F.length?[430,1062]:[40,1040],step=n>1?Math.min(W*.8,(area[1]-area[0]-W)/(n-1)):0,tot=W+step*(n-1),x0=F.length?area[1]-tot:(1080-tot)/2;
const pos=[...Array(n).keys()].map(i=>x0+i*step); let order=c.bags.map((b,i)=>({b,i}));
let slots=pos.slice(); if(n===3)slots=[pos[0],pos[2],pos[1]];
const ic=['M3 6h11v9H3zM14 9h4l3 3v3h-7zM7 18a2 2 0 100-4 2 2 0 000 4zM17 18a2 2 0 100-4 2 2 0 000 4z','M12 3l9 5v12h-4v-8H7v8H3V8zM9 14h6v2H9zM9 17h6v2H9z','M8 11a3 3 0 100-6 3 3 0 000 6zM16 11a3 3 0 100-6 3 3 0 000 6zM2 19c0-4 3-6 6-6s6 2 6 6zM15 19c0-2-.6-4-1.800-5.300.8-.4 1.800-.7 2.800-.7 3 0 6 2 6 6z','M12 2l8 3v6c0 5-3.500 9-8 11-4.500-2-8-6-8-11V5zM10.800 15.500l5.700-5.700-1.500-1.500-4.200 4.200-1.900-1.900-1.500 1.500z'];
const html=`<style>${font('P','Playfair900.woff2',900)}${font('M','Montserrat600.woff2',600)}${font('M','Montserrat800.woff2',800)}
*{margin:0;box-sizing:border-box}body{width:1080px;height:1350px;position:relative;overflow:hidden}
.bg{position:absolute;inset:0;background:url(${uri(c.bg,mime(c.bg))}) 50% ${c.bgY??100}%/cover;filter:saturate(1.15) sepia(.08)}
.v{position:absolute;inset:0;background:linear-gradient(to bottom,${T.w}.97) 0,${T.w}.9) 32%,${T.w}.45) 46%,${T.w}0) 62%)}
.v2{position:absolute;inset:0;${F.length&&!T.dark?`background:linear-gradient(to right,${T.w}.86) 0,${T.w}.6) 36%,${T.w}0) 52%)`:''};-webkit-mask:linear-gradient(to bottom,transparent 38%,#000 48%,#000 70%,transparent 80%)}
.sw{position:absolute;inset:0}.logo{position:absolute;top:24px;left:410px;width:260px;filter:drop-shadow(0 6px 10px rgba(40,15,0,.4))}
.h{position:absolute;top:212px;width:1080px;text-align:center;font-family:P;font-variant-numeric:lining-nums;line-height:1.02;white-space:nowrap}.h div{width:max-content;margin:0 auto;padding:0 14px 26px}.h .l1,.h .l2{margin-bottom:-20px}
.l1,.l2{-webkit-text-stroke:0;filter:drop-shadow(0 1px 0 ${T.dark?'#7a4a06':'#fff'}) drop-shadow(0 5px 4px rgba(40,15,0,.38));-webkit-background-clip:text;background-clip:text;color:transparent}
.l1{background-image:linear-gradient(${T.dark?'#ffe08a,#d99a1e':T.d+','+T.d})}.l2{background-image:linear-gradient(${T.dark?'#ffffff,#dfe8ff':T.a+','+T.a2})}
.r{position:relative;width:max-content!important;margin:12px auto 0!important;padding:11px 54px!important;background:linear-gradient(${T.m},${T.d});color:#fff;font:800 28px M;letter-spacing:2px;text-transform:uppercase;clip-path:polygon(0 0,100% 0,97.500% 50%,100% 100%,0 100%,2.500% 50%)}
.s{font:600 21px M;letter-spacing:1px;color:${T.dark?'#fff':T.d};margin-top:12px;text-transform:uppercase;${T.dark?'text-shadow:0 2px 6px #000':''}}
.f{position:absolute;left:52px;top:${c.featTop||640}px;width:385px}.f>div{display:flex;gap:16px;align-items:center;padding:14px 0;border-bottom:1px solid ${T.dark?'rgba(255,255,255,.35)':'rgba(90,40,10,.22)'}}.f>div:last-child{border:0}
.f svg{width:66px;height:66px;flex:none}.f b{display:block;font:800 23px M;color:${T.dark?'#fff':T.d}}.f span{font:600 17px/1.25 M;color:${T.dark?'#e6edff':'#4a2a18'}}${T.dark?'.f{background:rgba(8,24,80,.78);border-radius:22px;padding:6px 18px;left:30px}':''}
.bag{position:absolute;filter:drop-shadow(10px 12px 12px rgba(30,12,0,.5))}.g{position:absolute;height:44px;background:radial-gradient(closest-side,rgba(20,8,0,.75),transparent)}
.w{position:absolute;left:34px;right:34px;bottom:58px;height:106px;border-radius:30px;border:3px solid #e0b04a;background:linear-gradient(${T.m},${T.d});display:flex;align-items:center;justify-content:center;gap:20px;color:#fff;box-shadow:0 8px 20px rgba(0,0,0,.45)}
.w svg{width:74px}.w i{font:italic 900 30px P;color:#ffe3a0}.w b{font:800 45px M}.w em{font:600 24px M;font-style:normal;margin-right:8px}
.x{position:absolute;bottom:0;width:100%;height:50px;background:${T.d};color:#fff;font:600 18px/50px M;letter-spacing:2px;text-align:center}</style>
<div class=bg></div><div class=v></div><div class=v2></div>
<svg class=sw viewBox="0 0 1080 1350"><g fill="none" stroke-linecap="round"><path d="M-20 190C120 150 230 80 300-20L-20-20Z" fill="${T.m}" opacity=".95"/><path d="M1100 190C960 150 850 80 780-20L1100-20Z" fill="${T.m}" opacity=".95"/><path d="M-20 196C125 155 236 84 308-20M1100 196C955 155 844 84 772-20" stroke="#e5b54c" stroke-width="9"/></g></svg>
<img class=logo src="${uri(path.join(R,'assets/logo.png'),'image/png')}">
<div class=h><div class=l1>${esc(c.line1)}</div><div class=l2>${esc(c.line2)}</div>${c.ribbon?`<div class=r>${esc(c.ribbon)}</div>`:''}<p class=s>${esc(c.sub)}</p></div>
${F.length?`<div class=f>${F.map((f,i)=>`<div><svg viewBox="-6 -6 36 36"><circle cx=12 cy=12 r=17 fill="${T.d}" stroke="#e0b04a" stroke-width="1.300"/><path fill="#fff" fill-rule="evenodd" d="${ic[i]}"/></svg><p><b>${esc(f[0])}</b><span>${esc(f[1])}</span></p></div>`).join('')}</div>`:''}
${order.map(({b,i})=>{const front=i===n-1&&n>1,h=front?H*1.05:H,w=h*.658,x=slots[i]-(w-W)/2,bt=front?B+14:B;return `<div class=g style="left:${x-20}px;width:${w+50}px;top:${bt-26}px"></div><img class=bag style="left:${Math.min(x,1074-w)}px;top:${bt-h}px;height:${h}px" src="${uri(path.join(R,'bags',b+'-50kg.png'),'image/png')}">`}).join('')}
<div class=w><svg viewBox="0 0 24 24"><circle cx=12 cy=12 r=12 fill="#25b84c"/><path fill="#fff" d="M8.200 5.500c.5-.2 1 0 1.200.5l.8 1.800c.2.4.1.900-.2 1.200l-.9.9c.8 1.700 2.200 3.100 3.900 3.900l.9-.9c.3-.3.8-.4 1.200-.2l1.800.8c.5.2.7.7.5 1.200l-.5 1.700c-.2.6-.7 1-1.300 1C10.300 17.400 5.900 13 5.900 7.700c0-.6.4-1.100 1-1.300z"/></svg><i>Distributor Enquiry</i><p><em>WhatsApp:</em><b>+91 79053 77971</b></p></div>
<div class=x>${esc(c.footer||'HOTELS  •  BAKERIES  •  CATERERS  •  RETAILERS  •  DISTRIBUTORS')}</div>`;
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1350}});await p.setContent(html);
const top=await p.evaluate(async()=>{await document.fonts.ready;const f=(q,max,w)=>{const e=document.querySelector(q);if(!e)return;let z=max;do e.style.fontSize=z+'px';while(e.offsetWidth>w&&(z-=2)>16)};f('.l1',112,980);f('.l2',124,980);f('.r',28,960);
const t=document.querySelector('.s').getBoundingClientRect().bottom,bags=[...document.querySelectorAll('.bag')];const y=Math.min(...bags.map(e=>e.getBoundingClientRect().top));return [Math.round(t),Math.round(y)]});
if(top[1]<top[0]+8&&!process.env.REFIT){await b.close();const t=require('os').tmpdir()+'/b2b_refit.json';fs.writeFileSync(t,JSON.stringify({...c,bagH:Math.floor(H-(top[0]+12-top[1])/1.05)}));const r=require('child_process').spawnSync(process.execPath,[__filename,t,out],{env:{...process.env,REFIT:'1'},stdio:'inherit'});process.exit(r.status)}
await p.screenshot({path:out,type:'jpeg',quality:93});await b.close();console.log('saved',out)})();
