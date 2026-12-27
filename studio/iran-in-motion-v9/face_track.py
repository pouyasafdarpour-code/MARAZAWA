from pathlib import Path
import json,subprocess,numpy as np
from PIL import Image,ImageDraw
import onnxruntime as ort
from pose_track import P,B,W,H,read
opt=ort.SessionOptions();opt.intra_op_num_threads=3;opt.inter_op_num_threads=1
sess=ort.InferenceSession(str(P/'.models/yunet.onnx'),sess_options=opt,providers=['CPUExecutionProvider']);name=sess.get_inputs()[0].name
names=[x.name for x in sess.get_outputs()]
def detect(im,mask):
 image=Image.fromarray(im).resize((360,640));canvas=Image.new('RGB',(640,640));canvas.paste(image,(140,0));a=np.asarray(canvas)[:,:,::-1].transpose(2,0,1)[None].astype(np.float32)
 outputs=dict(zip(names,sess.run(None,{name:a})));faces=[]
 for stride in [8,16,32]:
  score=np.sqrt(np.clip(outputs[f'cls_{stride}'].reshape(-1),0,1)*np.clip(outputs[f'obj_{stride}'].reshape(-1),0,1));sel=np.where(score>.55)[0]
  boxes=outputs[f'bbox_{stride}'].reshape(-1,4);kps=outputs[f'kps_{stride}'].reshape(-1,10)
  for j in sel:
   x=j%(640//stride);y=j//(640//stride);b=boxes[j];cx=(x+b[0])*stride;cy=(y+b[1])*stride;ww=np.exp(b[2])*stride;hh=np.exp(b[3])*stride
   rect=np.array([(cx-ww/2-140)*2,(cy-hh/2)*2,ww*2,hh*2]);center=(int(np.clip((cx-140)*2,0,W-1)),int(np.clip(cy*2,0,H-1)))
   if mask[center[1],center[0]]<100:continue
   pts=kps[j].reshape(5,2).copy();pts[:,0]=(pts[:,0]+x)*stride*2-280;pts[:,1]=(pts[:,1]+y)*stride*2
   faces.append((rect[2]*rect[3],rect,pts,float(score[j])))
 if not faces:return None
 _,rect,pts,score=max(faces,key=lambda v:v[0]);return {'box':rect.tolist(),'points':pts.tolist(),'score':score}
if __name__=='__main__':
 im=np.asarray(Image.open(P/'assets/wardrobe-reference.png').convert('RGB').resize((W,H)));r=detect(im,np.full((H,W),255,np.uint8));(P/'wardrobe-face.json').write_text(json.dumps(r))
 vr=subprocess.Popen([str(B/'ffmpeg.exe'),'-v','error','-i',str(P/'assets/reference-visual.mp4'),'-an','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
 mr=subprocess.Popen([str(B/'ffmpeg.exe'),'-v','error','-i',str(P/'assets/actor-mask.mkv'),'-an','-f','rawvideo','-pix_fmt','gray','-'],stdout=subprocess.PIPE)
 result=[];i=0
 while True:
  raw=vr.stdout.read(W*H*3);mask=mr.stdout.read(W*H)
  if len(raw)<W*H*3:break
  if i%2==0:
   im=np.frombuffer(raw,np.uint8).reshape(H,W,3);m=np.frombuffer(mask,np.uint8).reshape(H,W);r=detect(im,m);result.append({'frame':i,'face':r})
  i+=1
  if i%48==0:print('Face tracked',i,flush=True)
 (P/'face-track.json').write_text(json.dumps(result),encoding='utf8');print('Faces complete',sum(v['face'] is not None for v in result),len(result),flush=True)
