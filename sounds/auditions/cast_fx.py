from act import *
def comp(x,amt):p=np.sqrt(fl(x**2,12,'low').clip(1e-9));t=np.sqrt((x**2).mean());return x*np.minimum(3,(t/np.maximum(p,t*.15))**amt)
def room(x,rt,wet,lo):
    r=np.random.default_rng(3);n=int(rt*SR);ir=fl(r.standard_normal(n),lo,'low')*np.exp(-np.arange(n)/SR*6.9/rt)*np.minimum(1,np.arange(n)/(.012*SR));ir/=np.sqrt((ir**2).sum());y=np.concatenate([x,np.zeros(int(rt*.6*SR))]);return y+sg.fftconvolve(y,ir)[:len(y)]*wet
def under(x,semi,form):return world(x,max(45,med(x)*2**(semi/12)),1.,form)
def mix(x,L):
    n=max([len(x)]+[len(y)+d for y,d,g in L]);z=np.zeros(n);z[:len(x)]+=x
    for y,d,g in L:z[d:d+len(y)]+=y*g
    return z
def fx(x,k,hot):
    x=norm(fl(x,70,'high'));x=comp(x,.3);x=norm(pk(x,3200,.8,1.5))
    if k=='two':x=mix(x,[(norm(under(x,-1.5,.90)),int(.016*SR),.55)])            # Kairo's other half, just behind him
    if k=='hall':x=room(x,.7,.10,3200)
    if k=='god':x=room(np.tanh(1.2*mix(x,[(fl(norm(under(x,-12,.80)),2200,'low'),int(.012*SR),.50)])),1.1,.13,2600)
    if k=='choir':x=room(mix(x,[(norm(under(x,-7,.86)),int(.014*SR),.42),(norm(under(x,5,1.08)),int(.024*SR),.24),(fl(norm(under(x,-12,.80)),2000,'low'),0,.35)]),1.1,.12,3000)
    x=norm(x,.17 if hot else .15);x=np.tanh(x*1.15)/1.15;return x*min(1,.95/np.abs(x).max())
