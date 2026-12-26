# the acting stage: seed voice -> pitch, throat size and effort moved separately -> Pocket speaks the line in that manner
from eng import *;import pyworld as pw,json,soundfile as sf,re,subprocess
SR=24000
_p={}
def seed(kind,sid,text,rate=1.):
    if kind=='st':
        T=_p.setdefault('st',None) or supert();_p['st']=T;g=so.GenerationConfig();g.sid=sid;g.speed=rate;g.num_steps=14;g.extra={'lang':'en'};a=T.generate(text,g);return sg.resample_poly(np.array(a.samples),80,147).astype(float)
    if kind in('lib','vc'):
        from piper import PiperVoice,SynthesisConfig;import onnxruntime as ort
        n={'lib':'en_US-libritts_r-medium','vc':'en_GB-vctk-medium'}[kind]
        if kind not in _p:
            T=PiperVoice.load(f'dl/vits-piper-{n}/{n}.onnx');o=ort.SessionOptions();o.intra_op_num_threads=1;T.session=ort.InferenceSession(f'dl/vits-piper-{n}/{n}.onnx',o,providers=['CPUExecutionProvider']);_p[kind]=T
        T=_p[kind]
        if kind=='vc' and isinstance(sid,str):sid=T.config.speaker_id_map[sid]
        x=np.concatenate([c.audio_float_array for c in T.synthesize(text,SynthesisConfig(speaker_id=sid,noise_scale=.8,noise_w_scale=.9,length_scale=1/rate))]);return sg.resample_poly(x,160,147).astype(float)
    if kind=='ko':
        if 'ko' not in _p:
            K='../voice/m/kokoro-multi-lang-v1_0/';_p['ko']=so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(kokoro=so.OfflineTtsKokoroModelConfig(model=K+'model.onnx',voices=K+'voices.bin',tokens=K+'tokens.txt',data_dir=K+'espeak-ng-data',dict_dir=K+'dict',lexicon='../voice/lex.txt,'+K+'lexicon-zh.txt'),num_threads=1),max_num_sentences=1))
        return np.array(_p['ko'].generate(text,sid=sid,speed=rate).samples,float)
def world(x,target,rng=1.,form=1.,tilt=0.,breath=0.):
    """target: median pitch in Hz. rng: how far the tune swings. form: >1 smaller throat (younger). tilt: dB of extra push above 1.5 kHz"""
    x=x-np.mean(x);f,t=pw.harvest(x,SR,60,600);f=pw.stonemask(x,f,t,SR);sp=pw.cheaptrick(x,f,t,SR);ap=pw.d4c(x,f,t,SR);v=f>0;m=np.exp(np.median(np.log(f[v])))
    g=np.zeros_like(f);g[v]=target*np.exp(np.log(f[v]/m)*rng);n=sp.shape[1];q=np.arange(n);s=np.stack([np.interp(q/form,q,np.log(r)) for r in sp])
    hz=q*SR/2/(n-1);s+=np.log(10)/10*tilt*np.clip(np.log2(np.maximum(hz,1)/900),0,1.6)/1.6
    ap=np.clip(ap+breath*np.clip(hz/5000,0,1),0,1);return pw.synthesize(np.clip(g,0,900),np.exp(s).copy(order='C'),ap.copy(order='C'),SR)
def norm(x,r=.13):e=np.abs(x);a=e>.06*e.max();return x*(r/np.sqrt((x[a]**2).mean()))
def med(x):
    f,t=pw.harvest(np.asarray(x,float),SR,60,700);f=f[f>0];return float(np.exp(np.median(np.log(f)))) if len(f) else 0
def tail(x,th=.007):
    e=np.sqrt(sg.lfilter(np.ones(240)/240,1,x**2));i=np.where(e>th*max(1e-6,e.max()/.4))[0];x=x[max(0,i[0]-1700):i[-1]+1500].copy();x[-900:]*=np.linspace(1,0,900);return x
def pk(x,f,q,db):
    A=10**(db/40);w=2*np.pi*f/SR;a=np.sin(w)/(2*q);c=np.cos(w);return sg.lfilter([(1+a*A)/(1+a/A),-2*c/(1+a/A),(1-a*A)/(1+a/A)],[1,-2*c/(1+a/A),(1-a/A)/(1+a/A)],x)
def fl(x,f,k):return sg.sosfilt(sg.butter(2,f,k,fs=SR,output='sos'),x)
def pocketsay(ref,text,temp=.75,take=0):
    T=_p.setdefault('pk',None) or pocket();_p['pk']=T;g=so.GenerationConfig();g.reference_audio=ref.astype('f4');g.reference_sample_rate=SR;g.num_steps=6;g.extra={'temperature':str(temp),'seed':str(11+take*7)};return np.array(T.generate(text,g).samples,float)
def asr():
    if 'asr' not in _p:
        import glob;d=glob.glob('../voice/m/sherpa-onnx-whisper-base.en')[0]+'/';_p['asr']=so.OfflineRecognizer.from_whisper(encoder=d+'base.en-encoder.int8.onnx',decoder=d+'base.en-decoder.int8.onnx',tokens=d+'base.en-tokens.txt',num_threads=1)
    return _p['asr']
def heard(x):
    R=asr();s=R.create_stream();s.accept_waveform(16000,np.concatenate([np.zeros(4000),sg.resample_poly(x,2,3),np.zeros(6000)]).astype('f4'));R.decode_stream(s);return s.result.text.strip()
def match(a,b):
    import difflib;w=lambda s:re.sub("[^a-z ]",'',s.lower()).split();return difflib.SequenceMatcher(None,w(a),w(b)).ratio()
