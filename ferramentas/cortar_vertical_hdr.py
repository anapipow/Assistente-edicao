import json,subprocess,sys,re
# Cortes 3:4 de vídeo vertical HDR (iPhone): tonemap para SDR, crop 1080x1440 y=60, legenda .ass. Ajustar S, W, fix, cuts e OV para cada entrevista.
S="/tmp/claude-0/s/091940751065/scratchpad/"
W=json.load(open(S+"words2.json"))
fix={"Tuan":"Tuã","indigina,":"indigna,","indigina.":"indigna.","Mocasel,":"Mocarzel,","textura":"tessitura","mentira.":"mentindo.",
"pá,":"pai,","Semanovo,":"Semanovschi,","Seco,":"Secco,","treves.":"travellings.","treves":"travellings","o melhor pessoa":"a melhor pessoa","um filme do Orivão de Saravá":"o filme ~ ~ Dorivando Saravá","com ela.":"com elas.","beber ou morto,":"beber o morto,","o Mundo é":"o mundo é","é pai,":"é, pai,","fala, a porta contraplano.":"fala, ~ corta, contraplano.","assim, eu tenho":"~ eu tenho","vê -la,":"~ vê-la,"}
cuts=[("01_um-filme-de-retorno",42.71,98.57),("02_contracolonial",99.03,128.61),("03_o-tempo-do-filme",157.84,212.18),
("04_o-filho-e-o-celular",212.18,262.02),("05_a-melhor-pessoa",283.47,341.07),("06_nao-fazer-novela",341.85,364.87),
("07_sem-grua-sem-drone",395.81,418.17),("08_planta-uma-arvore",448.08,489.26),("09_seculares-e-gil",490.42,537.04)]
only=sys.argv[1:]
OV={'03':(157.69,212.35),'04':(212.30,262.20),'08':(447.78,489.47)}
def ts(t): t=max(t,0); return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
HDR="""[Script Info]
ScriptType: v4.00+
PlayResX: 216
PlayResY: 288
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: D,Montserrat CN Bold,11,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,0.7,0.3,2,8,8,26,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
TM="zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,eq=saturation=1.15"
for name,a,b in cuts:
  if only and name[:2] not in only: continue
  idx=[k for k,w in enumerate(W) if w[1]>=a-0.05 and w[1]<b-0.1]
  i,j=idx[0],idx[-1]
  st=max(W[i][1]-0.15, W[i-1][2]+0.03 if i else 0)
  en=min(W[j][2]+0.4, W[j+1][1]-0.03 if j+1<len(W) else 1e9)
  st,en=OV.get(name[:2],(st,en))
  ws=[[w[0],w[1]-st,w[2]-st] for w in W[i:j+1]]
  txt=" ".join(w[0] for w in ws)
  for k,v in fix.items():
    if " " in k: txt=txt.replace(k,v)
  # re-split keeping timings (phrase fixes keep word count)
  toks=txt.split(" "); assert len(toks)==len(ws),(name,len(toks),len(ws))
  for w,t in zip(ws,toks): w[0]=fix.get(t,t)
  ws=[w for w in ws if w[0]!='~']
  cap=True
  for w in ws:
    if cap: w[0]=w[0][0].upper()+w[0][1:]
    cap=w[0][-1] in ".?!"
  if ws[-1][0][-1] in ",;": ws[-1][0]=ws[-1][0][:-1]+"."
  elif ws[-1][0][-1] not in ".?!": ws[-1][0]+="."
  lines=[];cur=[]
  for w in ws:
    if cur and len(" ".join(x[0] for x in cur+[w]))>(33 if w[0][-1] in ".?!" else 30): lines.append(cur);cur=[]
    cur.append(w)
    L=len(" ".join(x[0] for x in cur))
    if (w[0][-1] in ".?!" and L>12) or (w[0][-1] in ",;:" and L>=18): lines.append(cur);cur=[]
  if cur: lines.append(cur)
  k=1
  while k<len(lines):
    if len(' '.join(x[0] for x in lines[k]))<=5 and len(' '.join(x[0] for x in lines[k-1]+lines[k]))<=34: lines[k-1]+=lines.pop(k)
    else: k+=1
  ev=[]
  for k,l in enumerate(lines):
    s=l[0][1]; e=lines[k+1][0][1] if k+1<len(lines) and lines[k+1][0][1]-l[-1][2]<0.8 else l[-1][2]+0.3
    ev.append(f"Dialogue: 0,{ts(s)},{ts(e)},D,,0,0,0,,{' '.join(x[0] for x in l)}")
  ass=S+f"out/{name}.ass"; open(ass,"w").write(HDR+"\n".join(ev)+"\n")
  open(S+f"out/{name}.txt","w").write("\n".join(' '.join(x[0] for x in l) for l in lines))
  d=en-st
  cmd=["ffmpeg","-v","error","-y","-ss",f"{st:.3f}","-t",f"{d:.3f}","-i",S+"dl/v.mp4",
   "-vf",f"crop=1080:1440:0:60,{TM},fps=30,ass={ass}","-af",f"afade=t=in:d=0.15,afade=t=out:st={d-0.3:.3f}:d=0.3",
   "-c:v","libx264","-crf","19","-preset","medium","-pix_fmt","yuv420p","-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709",
   "-c:a","aac","-b:a","192k","-movflags","+faststart",S+f"out/{name}.mp4"]
  subprocess.run(cmd,check=True); print(name,f"{st:.2f}-{en:.2f}",f"{d:.1f}s",flush=True)
