from cast import *
import soundfile as sf, sherpa_onnx, difflib
W='m/sherpa-onnx-whisper-base.en/base.en-'
R=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=W+'encoder.int8.onnx',decoder=W+'decoder.int8.onnx',tokens=W+'tokens.txt',num_threads=1)
nw=lambda t:''.join(re.sub("[^a-z0-9]",'',t.lower()))
def score(x,t):
    s=R.create_stream(); s.accept_waveform(SR,np.concatenate([np.zeros(4000,'f4'),x.astype('f4'),np.zeros(8000,'f4')])); R.decode_stream(s); return difflib.SequenceMatcher(None,nw(spoken(t)[0]),nw(s.result.text)).ratio(),s.result.text
J=jobs();T=load('cast.bin',th=1,lex='lex.txt');L=sys.argv[3:];i,n=int(sys.argv[1]),int(sys.argv[2])
for k in L[i::n]:
    w,t,h=J[k]; x0,_=sf.read(f'clips/{k}.wav'); best=(*score(x0,t),x0,'as is')
    for r,hh in((.9,.5),(.82,.35),(.78,.1),(.9,0)):
        x=make(T,w,t,r,hh); s=score(x,t)
        if s[0]>best[0]+.02: best=(*s,x,(r,hh))
        if best[0]>.95: break
    sf.write(f'clips/{k}.wav',best[2].astype('f4'),SR); print('%.2f'%best[0],k,t,'=>',best[1],best[3])
