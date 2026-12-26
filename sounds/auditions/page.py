import base64,json,os,io
from aud import O,L
from PIL import Image
NM=dict(kairo='Kairo',riala='Riala',jiro='Jiro',karialia='Karialia',oru='Master Oru',grib='Grib',syth='Syth',sythabsolute='Syth Absolute',narrator='The storyteller')
CO=dict(kairo='#7a5cff',riala='#d8344a',jiro='#ff5a3c',karialia='#e0457a',oru='#c9a24a',grib='#39b36b',syth='#5fcf9a',sythabsolute='#ff3b4e',narrator='#9fb0d0')
BOX=dict(kairo=(120,10,300,190),riala=(120,95,300,275),jiro=(95,70,275,250),karialia=(60,0,240,180),oru=(100,95,270,265),grib=(100,170,280,350),syth=(90,0,280,190),sythabsolute=(60,0,250,190))
B=lambda f:base64.b64encode(open(f,'rb').read()).decode()
def pic(c):
    if not os.path.exists(f'pt/{c}.jpg'):return ''
    i=Image.open(f'pt/{c}.jpg');k=i.width/360;i=i.crop(tuple(int(v*k) for v in BOX[c])).resize((240,240));b=io.BytesIO();i.save(b,'JPEG',quality=88);return base64.b64encode(b.getvalue()).decode()
D=[dict(id=c,nm=NM[c],col=CO[c],pic=pic(c),line=L[c],o=[dict(d=O[c][k][8],a=B(f'm/{c}{k}.mp3')) for k in range(4)]) for c in O]
H='''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Shattered Sky voice auditions</title><style>
*{box-sizing:border-box}body{margin:0;background:#12131c;color:#eceaf4;font:16px/1.45 system-ui,"Segoe UI",sans-serif;padding:28px 20px 130px}
main{max-width:980px;margin:0 auto}h1{font-size:30px;margin:0 0 6px;letter-spacing:-.01em}p.top{margin:0 0 26px;color:#b9b7cb;max-width:62ch}
section{display:grid;grid-template-columns:132px 1fr;gap:20px;padding:22px 0;border-top:1px solid #2c2e40}
.who img,.who .no{width:132px;height:132px;object-fit:cover;display:block;background:#262a3c}.who h2{margin:10px 0 0;font-size:19px;line-height:1.2}
.no{display:grid;place-items:center;font-size:46px;color:#9fb0d0}
.lines{margin:0 0 12px;color:#a5a3ba;font-size:14.5px}
.opts{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.o{display:grid;grid-template-columns:auto 1fr auto;gap:12px;align-items:center;background:#1c1e2c;border:2px solid #2c2e40;padding:10px 12px;min-height:74px}
.o.on{border-color:var(--c);background:#24263a}.o b{display:block;font-size:15px}.o span{font-size:14px;color:#c9c7d9}
button{font:inherit;color:inherit;cursor:pointer;border:0}button:focus-visible,textarea:focus-visible{outline:3px solid #fff;outline-offset:2px}
.play{width:46px;height:46px;background:var(--c);color:#fff;font-size:17px;display:grid;place-items:center}
.pick{background:#30334a;padding:9px 13px;font-size:14.5px}.o.on .pick{background:#fff;color:#12131c;font-weight:600}
.none{margin-top:10px;background:none;padding:6px 0;color:#c9c7d9;text-decoration:underline;font-size:14.5px}.none.on{color:#fff;font-weight:600}
textarea{display:none;width:100%;margin-top:6px;background:#1c1e2c;color:#fff;border:1px solid #4a4d68;padding:10px;font:inherit;font-size:15px;min-height:62px}textarea.on{display:block}
footer{position:fixed;left:0;right:0;bottom:0;background:#1c1e2c;border-top:1px solid #3a3d55;padding:14px 20px}
footer div{max-width:980px;margin:0 auto;display:flex;gap:16px;align-items:center;justify-content:space-between}#sum{font-size:14.5px;color:#d5d3e4;overflow-wrap:anywhere}
#copy{background:#fff;color:#12131c;font-weight:650;padding:12px 20px;white-space:nowrap}
@media(max-width:720px){section{grid-template-columns:72px 1fr;gap:14px}.who img,.who .no{width:72px;height:72px}.who h2{font-size:15px}.opts{grid-template-columns:1fr}}
</style></head><body><main><h1>Pick the voices</h1><p class="top">Each character says three of his own lines, calm and then loud. Press play, then pick the one that sounds like him. If none fit, say what you want and I'll make new ones.</p><div id="list"></div></main>
<footer><div><span id="sum">Nothing picked yet</span><button id="copy">Copy my picks</button></div></footer><script>
const D=__D__,P={},N={};let A=null,PB=null;const el=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e;};
function stop(){if(A){A.pause();A=null;}if(PB){PB.textContent='\\u25B6';PB.setAttribute('aria-label',PB.dataset.l);PB=null;}}
const text=()=>D.map(d=>P[d.id]==null?null:d.nm+': '+(P[d.id]==='x'?'none of these'+(N[d.id]?' ('+N[d.id]+')':''):'ABCD'[P[d.id]])).filter(Boolean).join(', ');
const sum=()=>{const t=text();document.getElementById('sum').textContent=t||'Nothing picked yet';};
D.forEach(d=>{const s=el('section');s.style.setProperty('--c',d.col);const w=el('div','who');if(d.pic){const i=el('img');i.src='data:image/jpeg;base64,'+d.pic;i.alt=d.nm;w.append(i);}else w.append(el('div','no','\\u201C'));w.append(el('h2','',d.nm));
 const r=el('div');r.append(el('p','lines',d.line.map(l=>'\\u201C'+l+'\\u201D').join('  ')));const g=el('div','opts'),C=[];
 const none=el('button','none','None of these fit'),ta=el('textarea');ta.placeholder='What should he sound like? For example: older, rougher, more playful';ta.setAttribute('aria-label','What should '+d.nm+' sound like?');
 const upd=()=>{C.forEach((c,k)=>{c.classList.toggle('on',P[d.id]===k);c.lastChild.textContent=P[d.id]===k?'Picked':'Pick';});none.classList.toggle('on',P[d.id]==='x');ta.classList.toggle('on',P[d.id]==='x');sum();};
 d.o.forEach((o,k)=>{const c=el('div','o'),p=el('button','play','\\u25B6'),t=el('div'),q=el('button','pick','Pick');p.dataset.l='Play '+d.nm+' '+'ABCD'[k];p.setAttribute('aria-label',p.dataset.l);t.append(el('b','','ABCD'[k]),el('span','',o.d));
  p.onclick=()=>{const same=PB===p;stop();if(same)return;PB=p;p.textContent='\\u25A0';p.setAttribute('aria-label','Stop');A=new Audio('data:audio/mpeg;base64,'+o.a);A.onended=stop;A.play();};
  q.onclick=()=>{P[d.id]=P[d.id]===k?null:k;upd();};c.append(p,t,q);C.push(c);g.append(c);});
 none.onclick=()=>{P[d.id]=P[d.id]==='x'?null:'x';upd();if(P[d.id])ta.focus();};ta.oninput=()=>{N[d.id]=ta.value.trim();sum();};r.append(g,none,ta);s.append(w,r);document.getElementById('list').append(s);});
document.getElementById('copy').onclick=async e=>{const t=text(),b=e.target;if(!t){b.textContent='Pick one first';setTimeout(()=>b.textContent='Copy my picks',1600);return;}let ok=0;try{await navigator.clipboard.writeText(t);ok=1;}catch(_){const a=el('textarea');a.value=t;a.style.cssText='display:block;position:fixed;top:0;left:0;width:10px;height:10px;opacity:0';document.body.append(a);a.select();ok=document.execCommand('copy');a.remove();}
 b.textContent=ok?'Copied. Paste it in the chat':'Select the text on the left';setTimeout(()=>b.textContent='Copy my picks',2600);};
</script></body></html>'''
open('/home/user/voice-auditions.html','w').write(H.replace('__D__',json.dumps(D)));print(os.path.getsize('/home/user/voice-auditions.html')//1024,'KB')
