import json,sys
W={"all":json.load(open("words6.json"))}
fix={}
def ts(t):
  t=max(t,0); return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
def make(key,a,b,out):
  ws=[(fix.get(w,w),s-a,e-a) for w,s,e in W[key] if s>=a-0.05 and s<b-0.1]
  ws=[list(w) for w in ws if w[0]]
  cap=True
  for w in ws:
    if cap and w[0]: w[0]=w[0][0].upper()+w[0][1:]
    cap=w[0][-1] in ".?!"
  if ws and ws[-1][0][-1] in ",;": ws[-1][0]=ws[-1][0][:-1]+"."
  elif ws and ws[-1][0][-1] not in ".?!": ws[-1][0]+="."
  lines=[];cur=[]
  for w in ws:
    cur.append(w); txt=" ".join(x[0] for x in cur)
    if len(txt)>=28 or w[0][-1] in ".,?!" and len(txt)>14:
      lines.append(cur);cur=[]
  if cur: lines.append(cur)
  hdr="""[Script Info]
ScriptType: v4.00+
PlayResX: 216
PlayResY: 288
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: D,Montserrat CN Bold,11,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,0.7,0.3,2,12,12,26,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
  ev=[]
  for i,l in enumerate(lines):
    s=l[0][1]; e=lines[i+1][0][1] if i+1<len(lines) and lines[i+1][0][1]-l[-1][2]<0.8 else l[-1][2]+0.3
    ev.append(f"Dialogue: 0,{ts(s)},{ts(e)},D,,0,0,0,,{' '.join(x[0] for x in l)}")
  open(out,"w").write(hdr+"\n".join(ev)+"\n")
make(*sys.argv[1:2],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4])
