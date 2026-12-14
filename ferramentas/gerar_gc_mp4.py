from PIL import Image,ImageDraw,ImageFont,ImageChops
import sys,os,subprocess
D="/tmp/claude-0/s/473134619744/scratchpad/idv/"
W,H=1080,1920; X0=84; FPS=30; DUR=6.0
FN=ImageFont.truetype(D+"Anton.ttf",66); FR=ImageFont.truetype(D+"Montserrat-500.ttf",31)
LOGO=Image.open(D+"logo_branca.png").getchannel("A")
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def inout(x): x=max(0,min(1,x)); return 3*x*x-2*x*x*x
def text_layer(names,roles,ybot=1560):
  L=Image.new("L",(W,H),0); d=ImageDraw.Draw(L); y=0; it=[]
  for n in names: it.append((FN,n,y,255)); y+=82
  y+=14
  for r in roles: it.append((FR,r,y+4,237)); y+=44
  h=y-8; top=ybot-h; right=0
  for f,s,yy,a in it:
    oy=d.textbbox((0,0),"H",font=f)[1]; d.text((X0+28,top+yy-oy),s,font=f,fill=a)
    right=max(right,X0+28+d.textlength(s,font=f))
  return L,top,h,int(right)
def frame(T,top,h,right,t,logo):
  out=1-ease((t-5.4)/0.5)
  A=Image.new("L",(W,H),0); d=ImageDraw.Draw(A)
  if logo:
    lwmax=(W-30-(right+30))/1.25; lh=min(h+20,150,int(lwmax*LOGO.height/LOGO.width)); lw=round(LOGO.width*lh/LOGO.height); Lg=LOGO.resize((lw,lh),Image.LANCZOS)
    start=X0+28; end=right+30
    # logo travel
    p=inout((t-0.35)/0.95); lx=start+(end-start)*p
    a_in=ease(t/0.3); a_out=1-ease((t-1.3)/0.3)
    la=a_in*a_out
    reveal=lx-12 if t<1.3 else W
    # curtain: text visible left of logo's left edge (soft 24px)
    m=Image.new("L",(W,H),0); md=ImageDraw.Draw(m)
    for k in range(24): md.rectangle([0,0,int(reveal-24+k),H],fill=int(255*(k+1)/24)) if reveal<W else None
    if reveal>=W: m=Image.new("L",(W,H),255)
    A=ImageChops.multiply(T,m)
    lt=ease((t-0.2)/0.4)  # line
    if la>0:
      ly=round(top+h/2-lh/2)
      # ghost trail (abstract motion)
      for g,ga in ((3,0.10),(2,0.18),(1,0.30)):
        gx=round(lx-g*22*min(1,4*p*(1-p)+0.001))
        layer=Image.new("L",(W,H),0); layer.paste(Lg,(gx,ly)); A=ImageChops.lighter(A,layer.point(lambda v:int(v*ga*la)))
      sx=1+0.25*ease((t-1.3)/0.3)
      Lg2=Lg if sx==1 else Lg.resize((round(lw*sx),lh),Image.LANCZOS)
      layer=Image.new("L",(W,H),0); layer.paste(Lg2,(round(lx),ly)); A=ImageChops.lighter(A,layer.point(lambda v:int(v*la)))
  else:
    lt=ease((t-0.1)/0.35)
    m=Image.new("L",(W,H),0); md=ImageDraw.Draw(m); p=inout((t-0.3)/0.7); rv=X0+(right+40-X0)*p
    for k in range(24): md.rectangle([0,0,int(rv-24+k),H],fill=int(255*(k+1)/24))
    A=ImageChops.multiply(T,m if p<1 else Image.new("L",(W,H),255))
  if lt>0: d=ImageDraw.Draw(A); d.rectangle([X0,top,X0+5,top+h*lt],fill=255)
  return A.point(lambda v:int(v*out))
O=sys.argv[1]; S=sys.argv[2] if len(sys.argv)>2 else None
for name,names,roles in [("GC_ze-enrique",["ZÉ ENRIQUE IGLESIAS"],["Idealizador, produtor cultural e diretor técnico","do Festival SSA Mapping"]),("GC_atlas-imaginario",["GABRIELA BILA","E DIOGO COSTA PINTO"],["Atlas Imaginário, Amazônia"])]:
  T,top,h,right=text_layer(names,roles)
  for logo,suf in ((True,"logo-cortina"),(False,"so-texto")):
    tmp=f"f4_{name}_{suf}"; os.makedirs(tmp,exist_ok=True)
    for i in range(int(DUR*FPS)):
      a=frame(T,top,h,right,i/FPS,logo); Image.merge("RGB",(a,a,a)).save(f"{tmp}/f{i:03d}.png",compress_level=1)
    subprocess.run(["ffmpeg","-v","error","-y","-framerate","30","-i",f"{tmp}/f%03d.png","-c:v","libx264","-crf","12","-preset","slow","-pix_fmt","yuv420p","-movflags","+faststart",f"{O}/{name}_animado_{suf}_mesclar-tela.mp4"],check=True)
