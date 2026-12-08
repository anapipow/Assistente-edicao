import cv2,sys,numpy as np
src,a,b=sys.argv[1],float(sys.argv[2]),float(sys.argv[3])
cap=cv2.VideoCapture(src); casc=cv2.CascadeClassifier(cv2.data.haarcascades+"haarcascade_frontalface_default.xml")
ts=[];xs=[]
t=a
while t<b:
  cap.set(cv2.CAP_PROP_POS_MSEC,t*1000); ok,f=cap.read()
  if ok:
    g=cv2.cvtColor(cv2.resize(f,(960,540)),cv2.COLOR_BGR2GRAY)
    fs=casc.detectMultiScale(g,1.1,6,minSize=(50,50))
    if len(fs):
      x,y,w,h=max(fs,key=lambda r:r[2]*r[3]); ts.append(t-a); xs.append((x+w/2)*2)
  t+=0.5
xs=np.array(xs); ts=np.array(ts)
med=np.median(xs); keep=abs(xs-med)<250; xs,ts=xs[keep],ts[keep]
# heavy smoothing: keyframes every 3s, mean in window
D=b-a; kt=np.arange(0,D+3,3.0); kx=[]
for k in kt:
  m=abs(ts-k)<2.5
  kx.append(xs[m].mean() if m.any() else med)
kx=np.clip(np.array(kx)-405,0,1920-810)
# piecewise linear expr
e=f"{kx[-1]:.0f}"
for i in range(len(kt)-2,-1,-1):
  t0,t1,x0,x1=kt[i],kt[i+1],kx[i],kx[i+1]
  e=f"if(lt(t\\,{t1:.2f})\\,{x0:.0f}+({x1-x0:.0f})*(t-{t0:.2f})/3\\,{e})"
print(e)
print(len(xs),"faces; centers",np.round(kx+405).astype(int).tolist(),file=sys.stderr)
