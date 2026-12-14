import sys,os,subprocess
sys.path.insert(0,".")
import importlib.util
spec=importlib.util.spec_from_file_location("g","gc2.py")
src=open("gc2.py").read().split("O=sys.argv[1]")[0]
exec(src)
from PIL import ImageFilter
_orig=frame
def frame_noshadow(names,roles,t):
  # rebuild without shadow: reuse frame but strip shadow by recomputing text layer
  global ImageFilter
  return _orig(names,roles,t)
O=sys.argv[1]
for name,names,roles in [("GC_ze-enrique",["ZÉ ENRIQUE IGLESIAS"],["Idealizador, produtor cultural e diretor técnico","do Festival SSA Mapping"]),("GC_atlas-imaginario",["GABRIELA BILA","E DIOGO COSTA PINTO"],["Atlas Imaginário, Amazônia"])]:
  for bgname,col in [("fundo-preto_mesclar-tela",(0,0,0)),("fundo-verde_chroma",(0,255,0))]:
    tmp=f"fr_{name}_{bgname}"; os.makedirs(tmp,exist_ok=True)
    for i in range(180):
      im=frame(names,roles,i/30)
      if bgname.startswith("fundo-verde") or True:
        # drop shadow: keep only near-white pixels' alpha weighted by brightness
        r,g,b,a=im.split()
        a=Image.merge("RGBA",(r,g,b,a)).convert("L").point(lambda v:v)  # luminance of premult? approximate below
      bg=Image.new("RGBA",im.size,col+(255,))
      txt=im.copy(); R,G,B,A=txt.split()
      # alpha of text only = luminance*alpha (shadow is black so drops out)
      L=R.point(lambda v:v)
      import PIL.ImageChops as C
      A2=C.multiply(A,L)
      white=Image.new("RGBA",im.size,(255,255,255,255)); white.putalpha(A2)
      bg.alpha_composite(white); bg.convert("RGB").save(f"{tmp}/f{i:03d}.png",compress_level=1)
    subprocess.run(["ffmpeg","-v","error","-y","-framerate","30","-i",f"{tmp}/f%03d.png","-c:v","libx264","-crf","12","-preset","slow","-pix_fmt","yuv420p","-movflags","+faststart",f"{O}/{name}_animado_{bgname}.mp4"],check=True)
