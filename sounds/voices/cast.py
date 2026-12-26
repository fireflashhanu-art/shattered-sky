"""Shattered Sky - the voices. Every speaker is a blend made for this game (nobody real, nobody imitated),
   spoken by Kokoro, an open speech model under the Apache 2.0 licence, then shaped here.
   python3 cast.py part of  ->  clips/<key>.mp3 for one share of the lines"""
import numpy as np, scipy.signal as sg, json, sys, os, re, subprocess, zlib
from tts import load, M
from probe import V, N, f0
SR=24000
# who: ({voice:share}, pitch, pace, loudness of the shout, extra)
CAST=dict(
 narrator=(dict(bf_emma=.5,af_heart=.5),1.0,.95,0,''),
 kairo=(dict(am_puck=.5,am_fenrir=.3,am_liam=.2),1.07,1.02,1,''),
 riala=(dict(bm_fable=.45,am_fenrir=.55),1.0,1.06,1,''),
 jiro=(dict(af_jessica=.45,bf_alice=.3,am_puck=.25),1.17,1.06,1,''),
 oru=(dict(bm_george=.55,bm_lewis=.45),.88,.90,.6,'old'),
 grib=(dict(af_sky=.5,am_echo=.5),1.34,.93,1,''),
 unit9=(dict(af_kore=.6,am_echo=.4),1.0,1.0,.3,'robot'),
 vesk=(dict(bm_lewis=.55,am_onyx=.45),.90,.94,.8,''),
 torg=(dict(am_onyx=.7,am_michael=.3),.76,.90,.8,'big'),
 nyx=(dict(am_michael=.65,af_nicole=.35),.96,.98,.5,''),
 kaelum=(dict(bm_daniel=.7,bm_fable=.3),.95,.92,.5,'hall'),
 syth=(dict(bm_george=.5,am_onyx=.5),.84,.92,.8,'hall'),
 kairosyth=(dict(am_puck=.5,am_fenrir=.3,am_liam=.2),.93,.94,.8,'under'),
 sythabsolute=(dict(am_onyx=.55,bm_george=.45),.80,.90,1,'god'),
 karialia=(dict(am_puck=.25,am_fenrir=.45,bm_fable=.3),1.0,1.04,1,'two'),
 vane=(dict(am_liam=.6,am_michael=.4),1.0,1.10,.6,''),
 zephyra=(dict(af_bella=.6,af_aoede=.4),1.0,1.04,.9,''),
 drakkon=(dict(am_onyx=.6,am_fenrir=.4),.80,.94,1,'big'),
 miraj=(dict(am_echo=.5,am_eric=.5),1.10,1.02,.6,'glass'),
 volta=(dict(am_eric=.6,am_puck=.4),1.05,1.14,1,''),
 mfusion=(dict(am_adam=.55,am_fenrir=.45),1.0,1.04,1,'two'))
IDS=list(CAST)
def voices():
    W=V.copy()
    for i,k in enumerate(IDS): W[i]=sum(V[N.index(n)]*w for n,w in CAST[k][0].items())
    W.tofile('cast.bin')
def key(t): return format(zlib.crc32(t.encode())&0xffffffff,'08x')
SAY=[(r'\bNo\. ?463',"number four sixty three"),(r'\bUnit-9',"Unit Nine"),(r'non-anomaly','non anomaly'),(r'"','')]
# how the names of this world are said
LEXI=dict(hah='h ˈ ɑ',hyah='h j ˈ ɑ',raah='ɹ ˈ ɑ',ugh='ˈ ʌ h',agh='ˈ ɑ h',gah='ɡ ˈ ɑ',kairo='k ˈ I ɹ O',riala='ɹ i ˈ ɑ l ə',jiro='ʤ ˈ i ɹ O',oru='ˈ O ɹ u',halden='h ˈ ɔ l d ə n',halvard='h ˈ æ l v ɑ ɹ d',halvards='h ˈ æ l v ɑ ɹ d z',grib='ɡ ɹ ˈ ɪ b',syth='s ˈ ɪ θ',gerald='ʤ ˈ ɛ ɹ ə l d',
 sevrin='s ˈ ɛ v ɹ ɪ n',ashfall='ˈ æ ʃ f ˌ ɔ l',worldbreaker='w ˈ ɜ ɹ l d b ɹ ˌ A k ə ɹ',non='n ˈ ɑ n',itemised='ˈ I t ə m ˌ I z d',hee='h ˈ i',vesk='v ˈ ɛ s k',nyx='n ˈ ɪ k s',torg='t ˈ ɔ ɹ ɡ',karialia='k ˌ ɑ ɹ i ˈ ɑ l i ə',
 kaelum='k ˈ A l ə m',zephyra='z ɛ f ˈ I ɹ ə',drakkon='d ɹ ˈ æ k ɑ n',miraj='m ɪ ɹ ˈ ɑ ʒ',volta='v ˈ O l t ə')
LEX={}
for l in open(M+'lexicon-us-en.txt',encoding='utf-8'):
    w,_,p=l.rstrip('\n').partition(' '); LEX.setdefault(w,p)
EXTRA={}
def say(w):                                              # a word the dictionary lacks: a name of ours, or a known word with an ending
    w=w.lower()
    if w in LEXI: return LEXI[w]
    if w in LEX: return LEX[w]
    for e in("'s","s'","s","'"):
        if w.endswith(e):
            r=say(w[:-len(e)]+('s' if e=="'" else ''))
            if e=="s'" and not r: r=None
            if r: q=r.split()[-1]; return r+('' if e=="'" else ' ᵻ z' if q in'szʃʒʧʤ' else ' s' if q in'ptkfθ' else ' z')
    for e in("ed","d"):
        if w.endswith(e) and say(w[:-len(e)]): r=say(w[:-len(e)]); q=r.split()[-1]; return r+(' ᵻ d' if q in'td' else ' t' if q in'pkfθsʃʧ' else ' d')
    if w.endswith('ing') and (say(w[:-3]) or say(w[:-3]+'e')): return (say(w[:-3]) or say(w[:-3]+'e'))+' ɪ ŋ'
def learn(ts):
    miss=set()
    for t in ts:
        for w in re.findall(r"[A-Za-z][A-Za-z']*",spoken(t)[0]):
            w=w.lower()
            if w in LEXI or w not in LEX:
                p=say(w)
                if p: EXTRA[w]=p
                else: miss.add(w)
    rest=[l for l in open(M+'lexicon-us-en.txt',encoding='utf-8') if l.split(' ',1)[0] not in EXTRA]
    open('lex.txt','w',encoding='utf-8').write(''.join(f'{w} {p}\n' for w,p in EXTRA.items())+''.join(rest)); return miss
KEEP={'i':'I',"i'm":"I'm","i'll":"I'll","i've":"I've"}
def spoken(t):
    t=t.replace('\u2019',"'"); L=re.sub('[^A-Za-z]','',t); shout=bool(L) and sum(c.isupper() for c in L)/len(L)>.6
    def low(m): w=m.group(0); return w if len(w)<2 or not w.isupper() else KEEP.get(w.lower(),w.lower())
    t=re.sub(r"[A-Za-z][A-Za-z']*",low,t); t=re.sub(r'(^|[.!?] +)([a-z])',lambda m:m.group(1)+m.group(2).upper(),t)
    for a,b in SAY: t=re.sub(a,b,t,flags=re.I)
    return re.sub(r'^\.\.\.+','',t).replace('...',', ').replace('?!','?').strip(), shout
def trim(x,th=.012,a=.02,b=.06):
    e=np.sqrt(sg.lfilter(np.ones(240)/240,1,x**2)); i=np.where(e>th)[0]
    if not len(i): return x
    x=x[max(0,i[0]-240-int(a*SR)):i[-1]+int(b*SR)].copy(); n=min(int(.05*SR),len(x)//3); x[-n:]*=np.linspace(1,0,n); m=min(120,len(x)//4); x[:m]*=np.linspace(0,1,m); return x
def rs(x,p): return np.interp(np.arange(0,len(x)-1,p),np.arange(len(x)),x)
def pk(x,f,q,db):
    A=10**(db/40);w=2*np.pi*f/SR;a=np.sin(w)/(2*q);c=np.cos(w); return sg.lfilter([(1+a*A)/(1+a/A),-2*c/(1+a/A),(1-a*A)/(1+a/A)],[1,-2*c/(1+a/A),(1-a/A)/(1+a/A)],x)
def fl(x,f,k): return sg.sosfilt(sg.butter(2,f,k,fs=SR,output='sos'),x)
def comp(x,amt): 
    p=np.sqrt(fl(x**2,12,'low').clip(1e-9)); t=np.sqrt((x**2).mean()); return x*np.minimum(4,(t/np.maximum(p,t*.12))**amt)
def room(x,rt,wet,lo=3500):
    r=np.random.default_rng(3); n=int(rt*SR); ir=fl(r.standard_normal(n),lo,'low')*np.exp(-np.arange(n)/SR*6.9/rt)*np.minimum(1,np.arange(n)/(.012*SR)); ir/=np.sqrt((ir**2).sum()); y=np.concatenate([x,np.zeros(int(rt*.7*SR))]); w=sg.fftconvolve(y,ir)[:len(y)]; return y+w*wet
def shape(x,who,hot):
    fx=CAST[who][4]; x=fl(x,75,'high'); x=comp(x,.35+.25*hot); x=x/np.max(np.abs(x))
    if hot: x=np.tanh(x*(1.2+1.5*hot)); x=pk(x,2600,.9,3.5*hot); x=pk(x,300,.9,-2*hot)
    else: x=pk(x,3000,.8,1.5)
    n=len(x)
    if fx=='two': d=int(.014*SR); y=rs(x,2**(-.35/12)); z=np.zeros(max(n,len(y)+d)); z[:n]+=x; z[d:d+len(y)]+=.75*y; x=z                    # two people, one mouth
    if fx in('under','god'):                                                                     # something larger saying it a moment later, an octave below
        P=stretch(x,.5 if fx=='god' else .56); z=np.zeros(max(n,len(P)+300)); z[:n]+=x; z[300:300+len(P)]+=(.48 if fx=='god' else .36)*fl(P,1500,'low'); x=z
    if fx=='robot': t=np.arange(n)/SR; x=.55*x+.65*x*np.sign(np.sin(2*np.pi*92*t)); q=np.round(x*22)/22; x=fl(.7*x+.3*q,5200,'low'); x=pk(x,1500,1.2,5)
    if fx=='glass': d=int(.045*SR); z=np.zeros(n+2*d); z[:n]+=x; z[d:d+n]+=.35*x; z[2*d:2*d+n]+=.18*x; x=z
    if fx=='big': x=pk(x,140,.8,4)
    if fx=='old': t=np.arange(n)/SR; x=x*(1+.10*np.sin(2*np.pi*5.2*t))
    if fx=='hall': x=room(x,.8,.18)
    if fx=='god': x=room(np.tanh(1.3*x),1.3,.24,2600)
    if fx=='under': x=room(x,.7,.22)
    e=np.abs(x); g=np.sqrt((x[e>.05*e.max()]**2).mean()); x=np.tanh(x/g*.20*(1.15 if hot else 1))
    return x*min(1,.95/np.max(np.abs(x)))
def stretch(x,p):                                                                                # lower the pitch, keep the length: overlapping grains
    y=rs(x,p); L=int(.05*SR); H=L//2; w=np.hanning(L); out=np.zeros(len(x)+L); r=len(y)/len(x)
    pos=0
    for i in range(0,len(x),H):
        c=int(i*r); s=y[c:c+L]
        if len(s)<L: break
        if i>0:                                                                                  # slide each grain to where it agrees with the last one
            best,bv=0,-1e9; ref=out[i:i+H]
            for d in range(0,int(.012*SR),6):
                q=y[c+d:c+d+H]
                if len(q)<H: break
                v=np.dot(ref,q)
                if v>bv: best,bv=d,v
            s=y[c+best:c+best+L]
            if len(s)<L: break
        out[i:i+L]+=s*w
    return out[:len(x)]
def effort(T,who,text,k):                                # not a word: a push of breath. short, hard attack, falls away
    _,p,sp,h,_f=CAST[who]; p2=p*(1.12 if k[-2]=='a' else 1.02); g=T.generate(text,sid=IDS.index(who),speed=max(.6,min(1.5,1.15*sp/p2))); x=trim(np.array(g.samples,dtype=float),.03,.004,.02)
    n=len(x); u=np.arange(n)/n; w=1+(.10*np.exp(-u*9)-.16*u**1.5); pos=np.cumsum(p2*w); x=np.interp(pos[pos<n-1],np.arange(n),x); m=int((.34 if k[-2]=='a' else .40)*SR); x=x[:m]; n=len(x); x*=np.minimum(1,(n-np.arange(n))/(n*.45))**1.3
    return shape(x,who,1.)
def make(T,who,text,rate=1.,hotter=None):
    s,shout=spoken(text); _,p,sp,h,_f=CAST[who]; hot=(1. if shout else .55 if text.rstrip().endswith('!') else 0)*h if hotter is None else hotter
    p2=p*(1+.07*hot); g=T.generate(s,sid=IDS.index(who),speed=max(.6,sp*rate*(1+.06*hot)/p2)); x=np.array(g.samples,dtype=float)
    return shape(rs(trim(x),p2),who,hot)
NAME={'NARRATOR':'narrator','MASTER ORU':'oru','ORU':'oru','UNIT-9':'unit9','KAIRO SYTH':'kairosyth','SYTH ABSOLUTE':'sythabsolute','MYSTERIOUS FUSION':'mfusion'}
def jobs():
    r=json.load(open('lines.json')); J={}
    for tag,who,t in r['L']:
        if tag in('P','C','H','F22','S1','K1','O1','S28','K28','O28','B2','B3'): J[key(t)]=(NAME.get(who,who.lower()),t,None)
    for f in r['F']:
        for i,s in enumerate(f['sp']): J[f"{f['id']}_s{i+1}"]=(f['id'],s if s[-1] in'!?' else s+'!',.8)
        J[f"{f['id']}_u"]=(f['id'],f['ult']+('' if f['ult'][-1]=='!' else '!'),1.)
    G=dict(a1='Hah!',a2='Hyah!',a3='Raah!',h1='Ugh!',h2='Agh!',h3='Gah!')
    for f in r['F']:
        if f['id']!='unit9':
            for k,t in G.items(): J[f"{f['id']}_{k}"]=(f['id'],t,1.)
    return J
