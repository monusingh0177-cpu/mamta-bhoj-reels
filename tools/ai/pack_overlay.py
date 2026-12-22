"""Paste the REAL pack PNG over the AI-drawn pack in every frame (tracks the red bag).
Usage: python3 tools/ai/pack_overlay.py raw.mp4 out.mp4 packs/<pack>.png  (init boxes/shot starts are set for the ai-demo config)"""
import sys,subprocess,numpy as np
from PIL import Image
raw,out,packp=sys.argv[1:4]
W,H=720,1280; fps=24
pack=Image.open(packp).convert("RGBA")
s=0.9375
init=[(457*s,405*s,710*s,706*s),(258*s,748*s,562*s,1072*s),(273*s,748*s,563*s,1053*s)]
starts=[0,int(6.2*fps+0.5),int(12.4*fps+0.5)]
dec=subprocess.Popen(["ffmpeg","-v","error","-i",raw,"-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(fps),"-i","-","-c:v","libx264","-crf","16","-preset","fast","-pix_fmt","yuv420p",out],stdin=subprocess.PIPE)
n=0;bb=None
while True:
    b=dec.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    a=np.frombuffer(b,np.uint8).reshape(H,W,3)
    for k,st in enumerate(starts):
        if n==st: bb=np.array(init[k],float); ib=bb.copy(); K=k
    x0,y0,x1,y1=bb; m=35 if K==0 else 60
    X0,Y0,X1,Y1=int(max(0,x0-m)),int(max(0,y0-m)),int(min(W,x1+m)),int(min(H,y1+m))
    sub=a[Y0:Y1,X0:X1].astype(int)
    r=(sub[...,0]>140)&(sub[...,1]<95)&(sub[...,2]<95)&(sub[...,0]-sub[...,1]>70)
    from scipy import ndimage
    lab,nl=ndimage.label(ndimage.binary_closing(r,iterations=4))
    if nl: sz=ndimage.sum(np.ones_like(lab),lab,range(1,nl+1)); r=lab==(int(np.argmax(sz))+1)
    ys,xs=np.where(r)
    if len(xs)>500:
        nb=np.array([np.percentile(xs,0.3)+X0,np.percentile(ys,0.3)+Y0,np.percentile(xs,99.7)+X0,np.percentile(ys,99.7)+Y0])
        # limit size change, keep aspect of previous roughly
        w0,h0=bb[2]-bb[0],bb[3]-bb[1]; w1,h1=nb[2]-nb[0],nb[3]-nb[1]
        w1=np.clip(w1,w0*0.9,w0*1.1); h1=np.clip(h1,h0*0.9,h0*1.1)
        lo,hi=((0.9,1.3) if K==0 else (0.85,1.4)); iw,ih=ib[2]-ib[0],ib[3]-ib[1]
        w1=np.clip(w1,iw*lo,iw*hi); h1=np.clip(h1,ih*lo,ih*hi)
        cx,cy=(nb[0]+nb[2])/2,(nb[1]+nb[3])/2
        nb=np.array([cx-w1/2,cy-h1/2,cx+w1/2,cy+h1/2])
        bb=0.25*bb+0.75*nb
    cx,cy=(bb[0]+bb[2])/2,(bb[1]+bb[3])/2; hw,hh=(bb[2]-bb[0])*0.55,(bb[3]-bb[1])*0.58; cy-=(bb[3]-bb[1])*0.05
    x0,y0,x1,y1=[int(round(v)) for v in (cx-hw,cy-hh,cx+hw,cy+hh)]
    im=Image.fromarray(a).convert("RGBA")
    im.alpha_composite(pack.resize((x1-x0,y1-y0),Image.LANCZOS),(x0,y0))
    enc.stdin.write(np.asarray(im.convert("RGB")).tobytes()); n+=1
enc.stdin.close(); enc.wait(); print("frames",n)
