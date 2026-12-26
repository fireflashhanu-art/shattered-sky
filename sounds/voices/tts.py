import sherpa_onnx, numpy as np, soundfile as sf, sys, time
M='m/kokoro-multi-lang-v1_0/'
def load(voices=M+'voices.bin',th=4,lex=M+'lexicon-us-en.txt'):
    c=sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(kokoro=sherpa_onnx.OfflineTtsKokoroModelConfig(model=M+'model.onnx',voices=voices,tokens=M+'tokens.txt',data_dir=M+'espeak-ng-data',dict_dir=M+'dict',lexicon=lex+','+M+'lexicon-zh.txt'),num_threads=th),max_num_sentences=1)
    return sherpa_onnx.OfflineTts(c)
if __name__=='__main__':
    t=load();print(t.num_speakers,t.sample_rate)
    s=time.time();a=t.generate("Two steps. I counted.",sid=18,speed=1.0);x=np.array(a.samples);print(len(x)/a.sample_rate,time.time()-s);sf.write('t.wav',x,a.sample_rate)
    import os;print(os.path.getsize(M+'voices.bin')/4/256)
