from faster_whisper import WhisperModel
import subprocess,numpy as np,json
m=WhisperModel("medium",device="cpu",compute_type="int8")
a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i","dl6/a.wav","-f","s16le","-ac","1","-ar","16000","-"],capture_output=True).stdout,np.int16).astype(np.float32)/32768
segs,_=m.transcribe(a,word_timestamps=True,vad_filter=True)
W=[(w.word.strip(),w.start,w.end) for s in segs for w in s.words]
json.dump(W,open("words6.json","w"),ensure_ascii=False)
