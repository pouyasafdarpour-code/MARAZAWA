"""Pose-warped costume layers from the generated wardrobe reference.
Video compositing preserves the original face, hands and performance.
"""
from pathlib import Path
import json,subprocess,sys,numpy as np
from PIL import Image,ImageFilter
from pose_track import read,predict,humanmask,P,B,W,H
RW,RH=W,H
S=.5 if '--fast' in sys.argv else 1.0
W,H=round(W*S),round(H*S)
raw=json.loads((P/'pose-track.json').read_text());poses=np.array([r['landmarks'] for r in raw]);conf=np.array([r['confidence'] for r in raw])
idx=np.arange(len(poses));good=conf>.65
for j in range(39):
 for k in range(2):poses[:,j,k]=np.interp(idx,idx[good],poses[good,j,k])
# Short symmetric smoothing avoids a lag behind the real gesture.
for j in range(39):
 for k in range(2):poses[:,j,k]=np.convolve(np.pad(poses[:,j,k],(1,1),mode='edge'),[.2,.6,.2],mode='valid')
base,_=predict(read(10),read(10,True));base=base[:,:2]
face_raw=json.loads((P/'face-track.json').read_text());face_good=[r for r in face_raw if r['face'] is not None];fi=np.array([r['frame'] for r in face_good]);fb=np.array([r['face']['box'] for r in face_good]);faces=np.column_stack([np.interp(idx,fi,fb[:,k]) for k in range(4)])
face_template=np.array(json.loads((P/'wardrobe-face.json').read_text())['box']);face_base=faces[240];bc=face_base[:2]+face_base[2:]/2
template=Image.open(P/'assets/wardrobe-reference.png').convert('RGB').resize((W,H),Image.Resampling.LANCZOS);rgb=np.asarray(template).astype(np.float32)
human=humanmask(np.asarray(template.resize((RW,RH))));human=np.asarray(Image.fromarray(human.astype(np.float32),'F').resize((W,H)));yy,xx=np.mgrid[:H,:W];yy=yy.astype(np.float32)/S;xx=xx.astype(np.float32)/S;xy=np.stack([xx,yy],axis=-1)
from collections import deque
small=human[::6,::6]>.35;seen=np.zeros_like(small);best=[]
for sy,sx in zip(*np.where(small)):
 if seen[sy,sx]:continue
 todo=deque([(sy,sx)]);seen[sy,sx]=1;part=[]
 while todo:
  y,x=todo.popleft();part.append((y,x))
  for ny,nx in [(y-1,x),(y+1,x),(y,x-1),(y,x+1)]:
   if 0<=ny<small.shape[0] and 0<=nx<small.shape[1] and small[ny,nx] and not seen[ny,nx]:seen[ny,nx]=1;todo.append((ny,nx))
 if len(part)>len(best):best=part
main=np.zeros_like(small,dtype=np.uint8);my,mx=zip(*best);main[my,mx]=255
human=human*np.asarray(Image.fromarray(main).resize((W,H),Image.Resampling.NEAREST))/255
green=(rgb[:,:,1]-rgb[:,:,0]>2)&(rgb[:,:,1]>rgb[:,:,0]*1.07)&(rgb[:,:,1]>rgb[:,:,2]*.98)
cream=(rgb.min(2)>80)&(rgb[:,:,0]-rgb[:,:,1]<30)&(rgb[:,:,1]-rgb[:,:,2]<42)&(rgb[:,:,0]>rgb[:,:,2])&(yy>500)&(yy<1030)
garment=(green|cream)&(human>.35)&(yy>220)&(xx>45)&(xx<670)
garment=np.asarray(Image.fromarray(garment.astype(np.uint8)*255).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.MinFilter(7)))>128
from PIL import ImageDraw
shirt=Image.new('L',(W,H));ImageDraw.Draw(shirt).polygon([(308*S,541*S),(417*S,553*S),(455*S,942*S),(271*S,932*S),(287*S,645*S)],fill=255)
garment|=np.asarray(shirt)>0
def distance(a,b):
 v=b-a;d=((xy-a)*v).sum(2)/(v@v);q=a+np.clip(d,0,1)[:,:,None]*v
 return np.linalg.norm(xy-q,axis=2)
sm=(base[11]+base[12])/2;hm=(base[23]+base[24])/2;shoulder=np.linalg.norm(base[11]-base[12])
scores=[distance(sm,hm)/(shoulder*.6)]
bones=[(12,14),(14,16),(11,13),(13,15)]
for a,b in bones:scores.append(distance(base[a],base[b])/(shoulder*.18))
kind=np.argmin(np.stack(scores),axis=0)
head_color=green|((rgb[:,:,0]-rgb[:,:,1]>8)&(rgb[:,:,0]-rgb[:,:,2]>20))|(rgb.max(2)<80)
head=(human>.9)&head_color&(yy<sm[1]+40)&(yy>210)&(xx>80)&(xx<640)
fx,fy,fw,fh=face_template
face_cut=((xx-(fx+fw/2))/(fw*.57))**2+((yy-(fy+fh/2))/(fh*.57))**2<1
head&=~face_cut
ai_skin=(rgb[:,:,0]>rgb[:,:,1]*1.12)&(rgb[:,:,0]>rgb[:,:,2]*1.2)&(rgb[:,:,1]>45)
head&=~(ai_skin&(yy>fy+fh*.8)&(abs(xx-(fx+fw/2))<fw*.45))
layers=[]
from PIL import ImageDraw
central=Image.new('L',(W,H));ImageDraw.Draw(central).polygon([(190*S,515*S),(510*S,515*S),(545*S,850*S),(600*S,1230*S),(120*S,1230*S),(175*S,850*S)],fill=255)
for part in range(5):
 m=garment&~head&(np.asarray(central)>0) if part==0 else np.zeros((H,W),bool)
 # Forearm fabric stops short of the wrist; the original hands remain visible.
 if part in [2,4]:
  a,b=bones[part-1];v=base[b]-base[a];u=((xy-base[a])*v).sum(2)/(v@v);m&=u<.72
 rgba=np.dstack([rgb.astype(np.uint8),(m.astype(np.uint8)*255)])
 img=Image.fromarray(rgba,'RGBA');alpha=img.getchannel('A').filter(ImageFilter.GaussianBlur(.6));img.putalpha(alpha);layers.append(img)
headfade=np.clip((sm[1]+40-yy)/60,0,1)
headimg=Image.fromarray(np.dstack([rgb.astype(np.uint8),(head.astype(np.float32)*headfade*255).astype(np.uint8)]),'RGBA');headimg.putalpha(headimg.getchannel('A').filter(ImageFilter.GaussianBlur(.5)))
def warp(img,src,dst):
 a=np.column_stack([dst*S,np.ones(3)]);m=np.linalg.solve(a,src*S).T
 return img.transform((W,H),Image.Transform.AFFINE,tuple(m.flatten()),Image.Resampling.BILINEAR)
def bone_triangle(points,a,b):
 v=points[b]-points[a];n=np.array([-v[1],v[0]]);return np.array([points[a],points[b],points[a]+n])
def costume(im,mask,i):
 lm=poses[min(i,len(poses)-1),:,:2].copy();fbox=faces[min(i,len(faces)-1)];fc0=fbox[:2]+fbox[2:]/2
 if i>216:
  for j in [11,12,23,24]:lm[j]=(base[j]-bc)*(fbox[2:]/face_base[2:])+fc0
 result=Image.fromarray(im).convert('RGBA');outfit=Image.new('RGBA',(W,H))
 src=np.array([base[12],base[11],(base[23]+base[24])/2]);dst=np.array([lm[12],lm[11],(lm[23]+lm[24])/2])
 if abs(np.linalg.det(np.column_stack([dst,np.ones(3)])))<30:dst[1,0]+=8
 outfit=Image.alpha_composite(outfit,warp(layers[0],src,dst))
 def head_triangle(points):
  mid=(points[7]+points[8])/2;mid=mid-np.array([.8*(points[0,0]-mid[0]),0])
  scale=max(30,abs((points[11,1]+points[12,1])/2-mid[1]));roll=np.arctan2(points[7,1]-points[8,1],points[7,0]-points[8,0]);roll=np.clip(roll,-.22,.22)
  u=np.array([np.cos(roll),np.sin(roll)])*scale;v=np.array([-np.sin(roll),np.cos(roll)])*scale
  return np.array([mid,mid+u,mid+v])
 def face_triangle(b):
  x,y,w,h=b;return np.array([[x,y],[x+w,y],[x,y+h]])
 try:
  hood=warp(headimg,face_triangle(face_template),face_triangle(fbox));ha=np.array(hood.getchannel('A'));yaw=lm[0,0]-(lm[7,0]+lm[8,0])/2
  if abs(yaw)>fbox[2]*.16:
   front=xx>fc0[0]+fbox[2]*.15 if yaw>0 else xx<fc0[0]-fbox[2]*.15
   ha[front&(yy<fbox[1]+fbox[3]+70)]=0
  hood.putalpha(Image.fromarray(ha));outfit=Image.alpha_composite(outfit,hood)
 except np.linalg.LinAlgError:pass
 # Restore the real hands above every virtual garment layer.
 from PIL import ImageDraw
 hands=Image.new('L',(W,H));d=ImageDraw.Draw(hands)
 for a,b in [(16,20),(15,19)]:
  v=lm[b]-lm[a];r=max(8,np.linalg.norm(v)*.75);cx,cy=(lm[a]+lm[b])/2
  d.ellipse(((cx-r)*S,(cy-r)*S,(cx+r)*S,(cy+r)*S),fill=255)
 # Preserve the original expression inside the draped scarf opening.
 fx,fy,fw,fh=fbox;face=Image.new('L',(W,H));ImageDraw.Draw(face).ellipse(((fx-fw*.04)*S,(fy-fh*.04)*S,(fx+fw*1.04)*S,(fy+fh*1.04)*S),fill=255)
 handalpha=np.asarray(hands.filter(ImageFilter.GaussianBlur(2)))/255
 original=im.astype(np.float32);face_skin=(original[:,:,0]>original[:,:,1]*1.08)&(original[:,:,0]>original[:,:,2]*1.15)&(original[:,:,1]>35)
 handalpha*=face_skin
 central=(abs(xx-fc0[0])<fbox[2]*.7)&(yy>fbox[1]+fbox[3]-10)
 handalpha[central]=0
 facealpha=np.asarray(face.filter(ImageFilter.GaussianBlur(2)))/255*face_skin
 handalpha=np.maximum(handalpha,facealpha)
 ga=np.asarray(outfit.getchannel('A')).copy();ga=(ga*(1-handalpha)).astype(np.uint8);outfit.putalpha(Image.fromarray(ga))
 # Shade fitted three-quarter sleeves from the real moving upper arms.
 src=im.astype(np.float32);skin=(src[:,:,0]>src[:,:,1]*1.06)&(src[:,:,0]>src[:,:,2]*1.12)&(src[:,:,1]>35)&(mask>120)
 sw=np.linalg.norm(lm[11]-lm[12]);th=np.linalg.norm((lm[11]+lm[12])/2-(lm[23]+lm[24])/2);rw=max(sw,th*1.1);sleeve=np.zeros((H,W),np.float32)
 for aa,bb,cc in [(12,14,16),(11,13,15)]:
  for a,b,r0,r1 in [(lm[aa],lm[bb],rw*.18,rw*.14),(lm[bb],lm[bb]+.72*(lm[cc]-lm[bb]),rw*.14,rw*.11)]:
   v=b-a;u=np.clip(((xy-a)*v).sum(2)/max(v@v,1),0,1);q=a+u[:,:,None]*v;dist=np.linalg.norm(xy-q,axis=2);radius=r0+(r1-r0)*u
   sleeve=np.maximum(sleeve,np.clip((radius-dist)/2,0,1))
 shoulderband=(yy>fbox[1]+fbox[3]+12)&(yy<fbox[1]+fbox[3]+max(th*.8,45))&(abs(xx-fc0[0])>fbox[2]*.6)
 sleeve=np.maximum(sleeve,shoulderband.astype(np.float32))
 sleeve*=skin*(1-handalpha)
 shade=np.clip(src.mean(2)/135,.4,1.3)*(1+.035*np.sin(xx*.17+yy*.09))
 cloth=np.stack([31*shade,66*shade,57*shade],axis=-1).clip(0,255).astype(np.uint8)
 sleeve_layer=Image.fromarray(np.dstack([cloth,(sleeve*255).astype(np.uint8)]),'RGBA')
 result=Image.alpha_composite(result,sleeve_layer);result=Image.alpha_composite(result,outfit);out=np.array(result)[:,:,:3]
 # Cover the dress slit with matching dark fabric, preserving lighting and shoes.
 a=im.astype(np.float32);skin=(a[:,:,0]>a[:,:,1]*1.17)&(a[:,:,0]>a[:,:,2]*1.35)&(a[:,:,1]>40)&(mask>200)&(handalpha<.05)
 leg=np.zeros((H,W),bool)
 for aa,bb in [(23,25),(25,27),(24,26),(26,28)]:
  vv=lm[bb]-lm[aa];uu=np.clip(((xy-lm[aa])*vv).sum(2)/max(vv@vv,1),0,1);leg|=np.linalg.norm(xy-(lm[aa]+uu[:,:,None]*vv),axis=2)<rw*.2
 skin&=leg
 if i>204:skin[:]=False
 for aa,bb in [(13,15),(14,16)]:
  vv=lm[bb]-lm[aa];uu=np.clip(((xy-lm[aa])*vv).sum(2)/max(vv@vv,1),0,1);skin&=np.linalg.norm(xy-(lm[aa]+uu[:,:,None]*vv),axis=2)>rw*.2
 shade=np.clip(a.mean(2)/120,.45,1.8);fabric=np.stack([20*shade,25*shade,24*shade],axis=-1).astype(np.uint8);out[skin]=fabric[skin]
 newmask=np.maximum(mask,ga)
 return out,newmask
if __name__=='__main__':
 import sys
 if '--test' in sys.argv:
  for t in [0,1.5,2.5,4,6,8,10,13,14.8]:
   im=np.asarray(Image.fromarray(read(t)).resize((W,H)));m=np.asarray(Image.fromarray(read(t,True)).resize((W,H)));o,a=costume(im,m,round(t*24));bg=np.full_like(o,[232,231,222]);w=a[:,:,None]/255
   Image.fromarray((o*w+bg*(1-w)).astype(np.uint8)).save(P/'review'/f'costume-{t}.jpg');print('Wardrobe test',t,flush=True)
 else:
  vr=subprocess.Popen([str(B/'ffmpeg.exe'),'-v','error','-i',str(P/'assets/reference-visual.mp4'),'-an','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
  mr=subprocess.Popen([str(B/'ffmpeg.exe'),'-v','error','-i',str(P/'assets/actor-mask.mkv'),'-an','-f','rawvideo','-pix_fmt','gray','-'],stdout=subprocess.PIPE)
  vw=subprocess.Popen([str(B/'ffmpeg.exe'),'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-an','-c:v','libx264','-preset','fast','-crf','15','-pix_fmt','yuv420p',str(P/'assets/costume-visual.mp4')],stdin=subprocess.PIPE)
  mw=subprocess.Popen([str(B/'ffmpeg.exe'),'-v','error','-y','-f','rawvideo','-pix_fmt','gray','-s',f'{W}x{H}','-r','24','-i','-','-an','-c:v','ffv1',str(P/'assets/costume-mask.mkv')],stdin=subprocess.PIPE)
  cw=subprocess.Popen([str(B/'ffmpeg.exe'),'-v','error','-y','-f','rawvideo','-pix_fmt','gray','-s',f'{W}x{H}','-r','24','-i','-','-an','-c:v','ffv1',str(P/'assets/costume-change.mkv')],stdin=subprocess.PIPE)
  i=0
  while True:
   raw=vr.stdout.read(RW*RH*3);mask=mr.stdout.read(RW*RH)
   if len(raw)<RW*RH*3:break
   im=np.asarray(Image.fromarray(np.frombuffer(raw,np.uint8).reshape(RH,RW,3)).resize((W,H)));m=np.asarray(Image.fromarray(np.frombuffer(mask,np.uint8).reshape(RH,RW)).resize((W,H)));out,a=costume(im,m,i)
   changed=(np.max(abs(out.astype(np.float32)-im.astype(np.float32)),axis=2)>2).astype(np.uint8)*255
   vw.stdin.write(out.tobytes());mw.stdin.write(a.tobytes());cw.stdin.write(changed.tobytes());i+=1
   if i%24==0:print('Costumed',i,flush=True)
  vw.stdin.close();mw.stdin.close();cw.stdin.close();vw.wait();mw.wait();cw.wait();print('Wardrobe complete',i,flush=True)
