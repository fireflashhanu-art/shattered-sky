import subprocess,base64,json,glob,os
from concurrent.futures import ThreadPoolExecutor
os.makedirs('mp3',exist_ok=True)
def f(p):
    k=os.path.basename(p)[:-4]; subprocess.run(['ffmpeg','-y','-loglevel','error','-i',p,'-c:a','libmp3lame','-b:a','40k','-ar','24000','-ac','1','-id3v2_version','0','-write_xing','0',f'mp3/{k}.mp3'],check=True); return k,base64.b64encode(open(f'mp3/{k}.mp3','rb').read()).decode()
with ThreadPoolExecutor(4) as e: D=dict(e.map(f,sorted(glob.glob('clips/*.wav'))))
json.dump(D,open('voices.json','w')); print(len(D),sum(map(len,D.values()))//1024,'KB b64')
