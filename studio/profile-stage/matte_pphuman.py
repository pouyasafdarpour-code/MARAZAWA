"""Local human matte using OpenCV Zoo PPHumanSeg through ONNX Runtime.

Model: human_segmentation_pphumanseg_2023mar.onnx, Apache-2.0.
No source video or audio is uploaded by this script.
"""
from pathlib import Path
import os,subprocess,json,hashlib
os.environ['OMP_NUM_THREADS']='4'
import numpy as np
from PIL import Image,ImageFilter
import onnxruntime as ort
P=Path(__file__).resolve().parent
import os
B=Path(os.environ['FFMPEG_BIN'])
V=P/'assets/reference-visual.mp4'
W,H=720,1280
opt=ort.SessionOptions();opt.intra_op_num_threads=4;opt.inter_op_num_threads=1
session=ort.InferenceSession(str(P/'.models/pphumanseg.onnx'),sess_options=opt,providers=['CPUExecutionProvider'])
name=session.get_inputs()[0].name
portrait=np.asarray(Image.open(P/'review/ref-2.5.png').convert('RGB')).astype(np.float32)
plate=np.asarray(Image.open(P/'review/ref-0.png').convert('RGB')).astype(np.float32).copy()
plate[150:430,30:355]=portrait[150:430,30:355]
yy,xx=np.mgrid[:H,:W]
def box(a,r):
 a=np.pad(a,((r,r),(r,r)),mode='edge');a=np.pad(a,((1,0),(1,0))).cumsum(0,dtype=np.float64).cumsum(1,dtype=np.float64);k=2*r+1
 return ((a[k:,k:]-a[:-k,k:]-a[k:,:-k]+a[:-k,:-k])/(k*k)).astype(np.float32)
def guided(im,p):
 g=im.mean(2).astype(np.float32)/255
 mi=box(g,5);mp=box(p,5);var=box(g*g,5)-mi*mi;cov=box(g*p,5)-mi*mp
 a=cov/(var+.001);b=mp-a*mi
 return box(a,5)*g+box(b,5)
def get_mask(im,t):
 small=np.asarray(Image.fromarray(im).resize((192,192),Image.Resampling.BILINEAR)).astype(np.float32)/127.5-1
 out=session.run(None,{name:small.transpose(2,0,1)[None]})[0][0]
 if out.min()<0 or out.max()>1.001:
  exp=np.exp(out-out.max(0,keepdims=True));out=exp/exp.sum(0,keepdims=True)
 prob=np.asarray(Image.fromarray(out[1].astype(np.float32),'F').resize((W,H),Image.Resampling.BILINEAR))
 prob=guided(im,prob)
 alpha=np.clip((prob-.30)/.40,0,1)
 delta=np.max(abs(im.astype(np.float32)-plate),axis=2)
 gate=np.clip((delta-16)/30,0,1)
 alpha=np.where(alpha>.98,alpha,alpha*gate)
 if t<.58:
  circle=((xx-192)/136)**2+((yy-315)/140)**2<1;alpha[circle]=1
 if t>1.7:
  region=((xx-126)/97)**2+((yy-279)/100)**2<1
  alpha[region]=0
 a=im.astype(np.float32)
 green=(a[:,:,1]-a[:,:,0]>6)&(a[:,:,1]>a[:,:,0]*1.07)&(a[:,:,1]>a[:,:,2]*1.07)
 alpha[green&(alpha<.99)]=0
 return np.asarray(Image.fromarray((np.clip(alpha,0,1)*255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.3)))
def read_frame(t):
 r=subprocess.run([str(B/'ffmpeg.exe'),'-v','error','-ss',str(t),'-i',str(V),'-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True)
 return np.frombuffer(r.stdout,np.uint8).reshape(H,W,3).copy()
if __name__=='__main__':
 import sys
 print('Model input:',session.get_inputs()[0].shape,'output:',session.get_outputs()[0].shape,flush=True)
 if '--test' in sys.argv:
  for t in [0,1.5,2.5,6,8,10,13]:
   im=read_frame(t);m=get_mask(im,t);bg=np.full_like(im,[232,231,222]);a=m[:,:,None]/255
   Image.fromarray((im*a+bg*(1-a)).astype(np.uint8)).save(P/'review'/f'human-{t}.png')
   print('Tested',t,flush=True)
 else:
  reader=subprocess.Popen([str(B/'ffmpeg.exe'),'-v','error','-i',str(V),'-an','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
  writer=subprocess.Popen([str(B/'ffmpeg.exe'),'-v','error','-y','-f','rawvideo','-pix_fmt','gray','-s','720x1280','-r','24','-i','-','-an','-c:v','ffv1',str(P/'assets/actor-mask.mkv')],stdin=subprocess.PIPE)
  i=0
  while True:
   raw=reader.stdout.read(W*H*3)
   if len(raw)<W*H*3:break
   im=np.frombuffer(raw,np.uint8).reshape(H,W,3);m=get_mask(im,i/24)
   writer.stdin.write(m.tobytes());i+=1
   if i%24==0:print('Isolated',i,'frames',flush=True)
  writer.stdin.close();writer.wait();reader.wait();assert writer.returncode==0
  (P/'matte-manifest.json').write_text(json.dumps({'model':'PPHumanSeg 2023mar, OpenCV Zoo','license':'Apache-2.0','model_sha256':hashlib.sha256((P/'.models/pphumanseg.onnx').read_bytes()).hexdigest(),'frames':i,'fps':24,'runtime':ort.__version__},indent=2),encoding='utf8')
  print('Actor frames:',i,flush=True)
