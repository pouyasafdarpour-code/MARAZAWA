from pathlib import Path
import subprocess,json,numpy as np
from PIL import Image,ImageDraw
import onnxruntime as ort
P=Path(__file__).resolve().parent
import os
B=Path(os.environ['FFMPEG_BIN'])
opt=ort.SessionOptions();opt.intra_op_num_threads=3;opt.inter_op_num_threads=1
sess=ort.InferenceSession(str(P/'.models/pose.onnx'),sess_options=opt,providers=['CPUExecutionProvider']);name=sess.get_inputs()[0].name
human=ort.InferenceSession(str(P/'.models/pphumanseg.onnx'),sess_options=opt,providers=['CPUExecutionProvider'])
W,H=720,1280
def read(t,mask=False):
 f=P/'assets/actor-mask.mkv' if mask else P/'assets/reference-visual.mp4';pix='gray' if mask else 'rgb24';shape=(H,W) if mask else (H,W,3)
 r=subprocess.run([str(B/'ffmpeg.exe'),'-v','error','-ss',str(t),'-i',str(f),'-frames:v','1','-f','rawvideo','-pix_fmt',pix,'-'],capture_output=True,check=True)
 return np.frombuffer(r.stdout,np.uint8).reshape(shape).copy()
def humanmask(im):
 a=np.asarray(Image.fromarray(im).resize((192,192))).astype(np.float32)/127.5-1
 out=human.run(None,{human.get_inputs()[0].name:a.transpose(2,0,1)[None]})[0][0][1]
 return np.asarray(Image.fromarray(out.astype(np.float32),'F').resize((W,H),Image.Resampling.BILINEAR))
def predict(im,mask):
 y,x=np.where(mask>.5 if mask.max()<=1 else mask>150)
 left,top,right,bottom=x.min(),y.min(),x.max(),y.max()
 side=max(right-left,bottom-top)*1.12;cx=(left+right)/2;cy=(top+bottom)/2
 box=(int(cx-side/2),int(cy-side/2),int(cx+side/2),int(cy+side/2));s=box[2]-box[0]
 crop=Image.fromarray(im).crop(box).resize((256,256),Image.Resampling.BILINEAR)
 a=np.asarray(crop).astype(np.float32)/255
 out=sess.run(None,{name:a[None]});lm=next(v for v in out if v.size==195).reshape(39,5).copy();conf=float(next(v for v in out if v.size==1).flatten()[0])
 lm[:,:2]=lm[:,:2]/256*s+np.array(box[:2]);lm[:,3:]=1/(1+np.exp(-np.clip(lm[:,3:],-50,50)))
 return lm,conf
def visualize(im,lm,t):
 pic=Image.fromarray(im);d=ImageDraw.Draw(pic)
 for i in [0,2,5,7,8,11,12,13,14,15,16,19,20,23,24,25,26]:
  x,y=lm[i,:2];d.ellipse((x-4,y-4,x+4,y+4),fill='#ff0044');d.text((x+5,y),str(i),fill='white',stroke_width=1,stroke_fill='black')
 pic.save(P/'review'/f'pose-{t}.jpg')
if __name__=='__main__':
 import sys
 if '--test' in sys.argv:
  for t in [0,1.5,2.5,4,6,8,10,13,14.8]:
   im=read(t);lm,c=predict(im,read(t,True));visualize(im,lm,t);print(t,round(c,3),flush=True)
  im=np.asarray(Image.open(P/'assets/wardrobe-reference.png').convert('RGB').resize((W,H)));lm,c=predict(im,humanmask(im));visualize(im,lm,'wardrobe');(P/'wardrobe-pose.json').write_text(json.dumps(lm.tolist()));print('Wardrobe',c)
 else:
  vr=subprocess.Popen([str(B/'ffmpeg.exe'),'-v','error','-i',str(P/'assets/reference-visual.mp4'),'-an','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
  mr=subprocess.Popen([str(B/'ffmpeg.exe'),'-v','error','-i',str(P/'assets/actor-mask.mkv'),'-an','-f','rawvideo','-pix_fmt','gray','-'],stdout=subprocess.PIPE)
  result=[]
  while True:
   raw=vr.stdout.read(W*H*3);mask=mr.stdout.read(W*H)
   if len(raw)<W*H*3:break
   im=np.frombuffer(raw,np.uint8).reshape(H,W,3);m=np.frombuffer(mask,np.uint8).reshape(H,W)
   lm,c=predict(im,m);result.append({'time':len(result)/24,'confidence':c,'landmarks':lm.tolist()})
   if len(result)%24==0:print('Tracked',len(result),flush=True)
  (P/'pose-track.json').write_text(json.dumps(result),encoding='utf8');print('Pose complete',len(result))
