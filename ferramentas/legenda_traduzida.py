import json,sys
S=json.load(open("segs5b.json")); T=json.load(open("tr5.json"))
a,b,out=float(sys.argv[1]),float(sys.argv[2]),sys.argv[3]
def ts(t): t=max(t,0); return f"0:{int(t//60):02d}:{t%60:05.2f}"
ev=[]
for s in S:
  k=f"{s['s']:.1f}"
  if k not in T or s['s']<a-0.3 or s['s']>=b: continue
  words=T[k].split(); W=s['w'] or [("",s['s'],s['e'])]
  lines=[];cur=[]
  for w in words:
    cur.append(w); tx=" ".join(cur)
    if len(tx)>=28 or (w[-1] in ".,?!:" and len(tx)>14): lines.append(tx);cur=[]
  if cur: lines.append(" ".join(cur))
  tot=sum(len(l) for l in lines); c=0
  for l in lines:
    f0=c/tot; c+=len(l); f1=c/tot
    i0=min(int(f0*len(W)),len(W)-1); i1=min(max(int(f1*len(W))-1,i0),len(W)-1)
    ev.append([W[i0][1]-a,W[i1][2]-a,l])
for i in range(len(ev)-1):
  ev[i+1][0]=max(ev[i+1][0],ev[i][1]-0.0) if ev[i+1][0]<ev[i][1] else ev[i+1][0]
  if ev[i+1][0]-ev[i][1]<0.8: ev[i][1]=ev[i+1][0]
  ev[i][1]=max(ev[i][1],ev[i][0]+0.6)
hdr=open("out3/A_cine_ninja.ass").read().split("[Events]")[0]
with open(out,"w") as f:
  f.write(hdr+"[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
  for s,e,l in ev: f.write(f"Dialogue: 0,{ts(s)},{ts(e)},D,,0,0,0,,{l}\n")
