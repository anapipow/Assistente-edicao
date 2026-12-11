import json,subprocess,sys,re
# Cortes 3:4 de vídeo vertical HDR (iPhone): tonemap SDR, crop 1080x1440 y=60, legenda .ass. Ajustar S, fix, cuts, OV (bordas) e JUMP (tirar trecho: início, fim, quadro congelado).
S="/tmp/claude-0/s/091940751065/scratchpad/e3/"
W=json.load(open(S+"words.json"))
for k,w in enumerate(W):
  if w[0]=="Olha," and abs(w[1]-351.73)<0.05: W[k]=["Olha,",368.6,369.2]
fix={"Lindoarte":"Linduarte","Cavalho,":"Carvalho,","toda a bíblia":"toda ~ biboca","Alfredo":"Manfredo","aruando,":"Aruanda,","aruanda,":"Aruanda,","amostra.":"mostra.","cineclubs,":"cineclubes,"}
cuts=[("01_como-comecou",50.14,103.26),("02_vladimir-e-o-nome",103.80,156.22),("03_nasce-na-universidade",158.70,216.64),
("04_aruanda-praia",225.06,271.62),("05_terra-do-documentario",287.60,346.42),("06_vitrine-do-cinema-paraibano",368.6,418.54),
("07_primavera-do-cinema-paraibano",419.56,474.92),("08_vao-fazer-barulho",475.40,529.90)]
only=sys.argv[1:]
JUMP={}
OV={}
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
  J=JUMP.get(name[:2])
  sh=lambda t:(t-st-((J[1]-J[0]) if J and t>=J[1]-0.05 else 0))
  ws=[[w[0],sh(w[1]),sh(w[2])] for w in W[i:j+1]]
  txt=" ".join(w[0] for w in ws)
  for k,v in fix.items():
    if " " in k: txt=txt.replace(k,v)
  # re-split keeping timings (phrase fixes keep word count)
  toks=txt.split(" "); assert len(toks)==len(ws),(name,len(toks),len(ws))
  for w,t in zip(ws,toks): w[0]=fix.get(t,t)
  ws=[w for w in ws if w[0]!='~']
  k=1
  while k<len(ws):
    if ws[k][0].startswith('-') and len(ws[k][0])>1: ws[k-1][0]+=ws[k][0]; ws[k-1][2]=ws[k][2]; ws.pop(k)
    else: k+=1
  for w in ws: w[0]=w[0].replace('_',' ')
  cap=True
  for w in ws:
    if cap: w[0]=w[0][0].upper()+w[0][1:]
    cap=w[0][-1] in ".?!" and not w[0].endswith("...")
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
  d=en-st-((J[1]-J[0]) if J else 0)
  cmd=["ffmpeg","-v","error","-y","-ss",f"{st:.3f}","-t",f"{d:.3f}","-i",S+"v.mp4",
   "-vf",f"crop=1080:1440:0:60,{TM},fps=30,ass={ass}","-af",f"afade=t=in:d=0.15,afade=t=out:st={d-0.3:.3f}:d=0.3",
   "-c:v","libx264","-crf","19","-preset","medium","-pix_fmt","yuv420p","-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709",
   "-c:a","aac","-b:a","192k","-movflags","+faststart",S+f"out/{name}.mp4"]
  if J:
    j0,j1,fz=J; vf=cmd[cmd.index("-vf")+1]; af=cmd[cmd.index("-af")+1]
    fc=(f"[0:v]trim=0:{fz-st},setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration={j0-fz}[v1];"
        f"[0:a]atrim=0:{j0-st},asetpts=PTS-STARTPTS[a1];[1:v]setpts=PTS-STARTPTS[v2];[1:a]asetpts=PTS-STARTPTS[a2];"
        f"[v1][a1][v2][a2]concat=n=2:v=1:a=1[cv][ca];[cv]{vf}[vo];[ca]{af}[ao]")
    k=cmd.index("-ss"); cmd=cmd[:k]+["-ss",f"{st:.3f}","-t",f"{j0-st:.3f}","-i",S+"v.mp4","-ss",f"{j1:.3f}","-t",f"{en-j1:.3f}","-i",S+"v.mp4"]+cmd[k+6:]
    k=cmd.index("-vf"); cmd=cmd[:k]+["-filter_complex",fc,"-map","[vo]","-map","[ao]"]+cmd[k+4:]
  subprocess.run(cmd,check=True); print(name,f"{st:.2f}-{en:.2f}",f"{d:.1f}s",flush=True)
