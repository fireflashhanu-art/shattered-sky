from aud import *
from act import *
import base64
from cast_fx import fx
os.makedirs('m',exist_ok=True)
def one(j):
    c,k=j;Y=[]
    for i in range(3):
        x,_=sf.read(f'a/{c}{k}_{i}.wav');x=fx(x,O[c][k][7],i>0 and c not in('oru','syth','narrator'));Y+=[x,np.zeros(int(SR*.32))]
    y=np.concatenate(Y[:-1]);sf.write(f'm/{c}{k}.wav',y,SR);subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'm/{c}{k}.wav','-ac','1','-b:a','64k',f'm/{c}{k}.mp3'],check=True);return c,k,stat(y,SR)
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor as E
    with E(4) as e:
        for r in e.map(one,[(c,k) for c in O for k in range(4)]):print(r[0],'ABCD'[r[1]],'%.0fHz range %.1f %.1fs'%(r[2][0],r[2][1],r[2][3]))
