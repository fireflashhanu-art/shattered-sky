import sherpa_onnx,sys,soundfile as sf,numpy as np,re,difflib
from cast import *
i,n=map(int,sys.argv[1:3]);W='m/sherpa-onnx-whisper-base.en/base.en-'
R=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=W+'encoder.int8.onnx',decoder=W+'decoder.int8.onnx',tokens=W+'tokens.txt',num_threads=1)
nw=lambda t:[w for w in re.sub("[^a-z0-9' ]",' ',t.lower().replace('-',' ')).split()]
for k,(w,t,h) in [q for q in sorted(jobs().items()) if not re.search('_[ah][123]$',q[0])][i::n]:
    if len(sys.argv)>3 and w!=sys.argv[3]: continue
    x,sr=sf.read(f'clips/{k}.wav',dtype='float32'); s=R.create_stream(); s.accept_waveform(sr,np.concatenate([np.zeros(4000,'f4'),x,np.zeros(8000,'f4')])); R.decode_stream(s); g=s.result.text
    a,b=nw(spoken(t)[0]),nw(g); print('%.2f %5.2fs %-12s %-12s %s  =>  %s'%(difflib.SequenceMatcher(None,''.join(a),''.join(b)).ratio(),len(x)/sr,k,w,t,g.strip()))
