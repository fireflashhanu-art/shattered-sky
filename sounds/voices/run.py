from cast import *
import soundfile as sf
i,n=map(int,sys.argv[1:3]); J=sorted(jobs().items()); os.makedirs('clips',exist_ok=True); T=load('cast.bin',th=1,lex='lex.txt')
for k,(w,t,h) in J[i::n]:
    if os.path.exists(f'clips/{k}.wav'): continue
    x=effort(T,w,t,k) if re.search('_[ah][123]$',k) else make(T,w,t,1.,h if h is None else h*CAST[w][3]); sf.write(f'clips/{k}.wav',x.astype('f4'),SR)
