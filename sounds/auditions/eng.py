import sherpa_onnx as so,numpy as np,scipy.signal as sg,sys,os
P='dl/sherpa-onnx-pocket-tts-int8-2026-01-26/';S='dl/sherpa-onnx-supertonic-3-tts-int8-2026-05-11/'
def pocket(th=1):
    return so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(pocket=so.OfflineTtsPocketModelConfig(lm_flow=P+'lm_flow.int8.onnx',lm_main=P+'lm_main.int8.onnx',encoder=P+'encoder.onnx',decoder=P+'decoder.int8.onnx',text_conditioner=P+'text_conditioner.onnx',vocab_json=P+'vocab.json',token_scores_json=P+'token_scores.json'),num_threads=th)))
def supert(th=1):
    return so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(supertonic=so.OfflineTtsSupertonicModelConfig(duration_predictor=S+'duration_predictor.int8.onnx',text_encoder=S+'text_encoder.int8.onnx',vector_estimator=S+'vector_estimator.int8.onnx',vocoder=S+'vocoder.int8.onnx',tts_json=S+'tts.json',unicode_indexer=S+'unicode_indexer.bin',voice_style=S+'voice.bin'),num_threads=th)))
def piper(n,th=1):
    d='dl/vits-piper-'+n+'/';return so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(vits=so.OfflineTtsVitsModelConfig(model=d+n+'.onnx',lexicon='',tokens=d+'tokens.txt',data_dir=d+'espeak-ng-data',noise_scale=.8,noise_scale_w=.95),num_threads=th)))
def f0s(x,sr):
    x=sg.resample_poly(x,1,max(1,round(sr/12000)));sr=sr/max(1,round(sr/12000));n=int(.04*sr);h=int(.01*sr);R=[]
    e=np.array([np.sqrt((x[i:i+n]**2).mean()) for i in range(0,len(x)-n,h)]);T=e.max()*.12
    for k,i in enumerate(range(0,len(x)-n,h)):
        if e[k]<T:continue
        w=x[i:i+n]*np.hanning(n);a=np.fft.irfft(np.abs(np.fft.rfft(w,4*n))**2)[:n];a/=np.fft.irfft(np.abs(np.fft.rfft(np.hanning(n),4*n))**2)[:n]+1e-9;a/=a[0]+1e-12
        lo,hi=int(sr/520),int(sr/60);hi=min(hi,int(n*.7));j=lo+np.argmax(a[lo:hi]-np.arange(hi-lo)*.0006)
        if a[j]>.5:R.append(sr/j)
    return np.array(R),e
def stat(x,sr):
    f,e=f0s(np.asarray(x,float),sr)
    if len(f)<5:return 0,0,0,len(x)/sr
    st=12*np.log2(f/np.median(f));st=st[np.abs(st)<11];d=20*np.log10(e[e>e.max()*.05]);return np.median(f),np.percentile(st,90)-np.percentile(st,10),d.std(),len(x)/sr
