import numpy as np, time
from tts import *
import sys
V=np.fromfile(M+'voices.bin','<f4').reshape(54,510,1,256)
def f0(x,sr):
    out=[]
    for i in range(0,len(x)-1200,400):
        w=x[i:i+1200]*np.hanning(1200)
        if np.sqrt((w**2).mean())<.02: continue
        a=np.correlate(w,w,'full')[1199:]; lo,hi=int(sr/420),int(sr/65); k=lo+np.argmax(a[lo:hi])
        if a[k]>.45*a[0]: out.append(sr/k)
    return (np.median(out),np.percentile(out,90)) if out else (0,0)
N='af_alloy af_aoede af_bella af_heart af_jessica af_kore af_nicole af_nova af_river af_sarah af_sky am_adam am_echo am_eric am_fenrir am_liam am_michael am_onyx am_puck am_santa bf_alice bf_emma bf_isabella bf_lily bm_daniel bm_fable bm_george bm_lewis'.split()
if __name__=='__main__':
    a,b=map(int,sys.argv[1:3]); t=load(th=1)
    for i in range(a,b):
        r=t.generate("You're late for training, again! What did I miss?",sid=i,speed=1.0); x=np.array(r.samples); print(i,N[i],'%.2fs f0 %.0f top %.0f rms %.3f'%(len(x)/24000,*f0(x,24000),np.sqrt((x**2).mean())))
