from PIL import Image,ImageDraw,ImageFont,ImageFilter
import sys,os,math,subprocess
D="/tmp/claude-0/s/473134619744/scratchpad/idv/"
W,H=1080,1920; X0=84
FN=ImageFont.truetype(D+"Anton.ttf",66); FR=ImageFont.truetype(D+"Montserrat-500.ttf",31)
LOGO=Image.open(D+"logo_branca.png")
def layout(names,roles,ybot=1560):
  d=ImageDraw.Draw(Image.new("L",(1,1)))
  items=[]; y=0
  for n in names: items.append(("n",n,y)); y+=82
  y+=14
  for r in roles: items.append(("r",r,y)); y+=44
  h=y-8; top=ybot-h
  return [(k,t,top+yy) for k,t,yy in items],top,h
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def frame(names,roles,t=None):
  items,top,h=layout(names,roles)
  txt=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(txt)
  if t is None: pl=1; pn=[1]*len(items); out=1; lg=0
  else:
    out=1-ease((t-5.4)/0.5)
    lg=ease(t/0.3)*(1-ease((t-0.9)/0.3))
    pl=ease((t-1.0)/0.35)
    pn=[ease((t-1.15-0.1*i)/0.45) for i in range(len(items))]
  # line
  lh=h*pl
  if lh>0: d.rectangle([X0,top,X0+5,top+lh],fill=(255,255,255,round(255*out)))
  for (k,s,y),p in zip(items,pn):
    if p<=0: continue
    f=FN if k=="n" else FR; a=round(255*p*out*(1 if k=="n" else 0.93))
    dx=round(-24*(1-p)); oy=d.textbbox((0,0),"H",font=f)[1]
    d.text((X0+28+dx,y-oy+(0 if k=="n" else 4)),s,font=f,fill=(255,255,255,a))
  if lg>0:
    lh2=120; sc=0.85+0.15*ease(t/0.3) if t<0.9 else 1
    L=LOGO.resize((round(LOGO.width*lh2*sc/LOGO.height),round(lh2*sc)),Image.LANCZOS)
    L.putalpha(L.getchannel("A").point(lambda v:round(v*lg)))
    cy=top+h/2-(t-0.9 if t>0.9 else 0)*40
    txt.alpha_composite(L,(X0,round(cy-L.height/2)))
  # soft shadow
  A=txt.getchannel("A")
  sh=Image.new("RGBA",(W,H),(0,0,0,0)); sh.putalpha(A.filter(ImageFilter.GaussianBlur(10)).point(lambda v:min(255,round(v*0.75))))
  sh2=Image.new("RGBA",(W,H),(0,0,0,0)); sh2.putalpha(A.filter(ImageFilter.GaussianBlur(2)).point(lambda v:round(v*0.45)))
  im=Image.alpha_composite(Image.alpha_composite(sh,sh2),txt)
  return im
def build(name,names,roles,outdir,tmp):
  frame(names,roles).save(f"{outdir}/{name}.png")
  os.makedirs(tmp,exist_ok=True)
  for i in range(180): frame(names,roles,i/30).save(f"{tmp}/f{i:03d}.png",compress_level=1)
  subprocess.run(["ffmpeg","-v","error","-y","-framerate","30","-i",f"{tmp}/f%03d.png","-c:v","prores_ks","-profile:v","4444","-pix_fmt","yuva444p10le","-vendor","apl0",f"{outdir}/{name}_animado.mov"],check=True)
O=sys.argv[1]
build("GC_ze-enrique",["ZÉ ENRIQUE IGLESIAS"],["Idealizador, produtor cultural e diretor técnico","do Festival SSA Mapping"],O,"fr_ze")
build("GC_atlas-imaginario",["GABRIELA BILA","E DIOGO COSTA PINTO"],["Atlas Imaginário, Amazônia"],O,"fr_at")
