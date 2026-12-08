from faster_whisper import WhisperModel
import sys
m=WhisperModel("medium",device="cpu",compute_type="int8")
import subprocess,numpy as np
a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",sys.argv[1],"-f","s16le","-ac","1","-ar","16000","-"],capture_output=True).stdout,np.int16).astype(np.float32)/32768
segs,_=m.transcribe(a,language="pt",vad_filter=True)
def t(s): return f"{int(s//60):02d}:{s%60:05.2f}"
with open(sys.argv[2],"w") as f:
  for s in segs:
    l=f"[{t(s.start)}-{t(s.end)}] {s.text.strip()}"; print(l); f.write(l+"\n")
