from pathlib import Path
import subprocess,json,hashlib
from PIL import Image,ImageDraw,ImageFilter
P=Path(__file__).resolve().parent
import os
B=Path(os.environ['FFMPEG_BIN'])
V=P/'assets/reference-visual.mp4'
shadow=Image.new('RGBA',(600,150),(0,0,0,0));ImageDraw.Draw(shadow).ellipse((70,50,530,98),fill=(28,30,25,85));shadow=shadow.filter(ImageFilter.GaussianBlur(17));shadow.save(P/'assets/contact-shadow.png')
graph="[1:v]tpad=stop_mode=clone:stop_duration=0.2,setpts=PTS-STARTPTS[ref];[5:v]tpad=stop_mode=clone:stop_duration=0.2,setpts=PTS-STARTPTS,scale=720:1280:flags=bicubic[edited];[7:v]tpad=stop_mode=clone:stop_duration=0.2,setpts=PTS-STARTPTS,scale=720:1280:flags=bilinear[changed];[ref][edited][changed]maskedmerge[clothed];[2:v]tpad=stop_mode=clone:stop_duration=0.2,setpts=PTS-STARTPTS[oldmask];[6:v]tpad=stop_mode=clone:stop_duration=0.2,setpts=PTS-STARTPTS,scale=720:1280[newmask];[oldmask][newmask]blend=all_mode=lighten[mask];[clothed][mask]alphamerge,scale=1080:1920:flags=lanczos[actor];[0:v][4:v]overlay=x='if(lt(t,1.7),0,if(lt(t,4.5),150,if(lt(t,8.5),-75,75)))':y=1735:enable='between(t,0.7,9)'[stage];[stage][actor]overlay=0:0:eof_action=repeat:shortest=0[scene];[8:v]tpad=start_mode=clone:start_duration=11,setpts=PTS-STARTPTS[fx];[scene][fx]overlay=0:0:eof_action=repeat:shortest=0,subtitles=captions.ass,format=yuv420p[out]"
out=P/'renders/MARAZAWA-V9-IRAN-IN-MOTION.mp4'
cmd=[str(B/'ffmpeg.exe'),'-hide_banner','-y','-i',str(P/'renders/stage-background.mp4'),'-i',str(V),'-i',str(P/'assets/actor-mask.mkv'),'-i',str(P/'assets/audio-master.wav'),'-loop','1','-i',str(P/'assets/contact-shadow.png'),'-i',str(P/'assets/costume-visual.mp4'),'-i',str(P/'assets/costume-mask.mkv'),'-i',str(P/'assets/costume-change.mkv'),'-i',str(P/'renders/iran-effects.mov'),'-filter_complex_threads','2','-filter_complex',graph,'-map','[out]','-map','3:a','-t','15.166667','-r','24','-c:v','libx264','-preset','fast','-crf','17','-c:a','aac','-b:a','256k','-movflags','+faststart',str(out)]
with (P/'compose.log').open('w',encoding='utf8') as log:subprocess.run(cmd,cwd=P,stdout=log,stderr=log,check=True)
probe=subprocess.run([str(B/'ffprobe.exe'),'-v','error','-show_format','-show_streams','-of','json',str(out)],capture_output=True,check=True);m=json.loads(probe.stdout);(P/'final-probe.json').write_bytes(probe.stdout)
r=subprocess.run([str(B/'ffmpeg.exe'),'-v','error','-i',str(out),'-f','null','-'],capture_output=True);assert r.returncode==0 and not r.stderr.strip(),r.stderr
v=next(s for s in m['streams'] if s['codec_type']=='video');a=next(s for s in m['streams'] if s['codec_type']=='audio');assert (v['width'],v['height'])==(1080,1920);assert v['codec_name']=='h264' and a['codec_name']=='aac'
assert abs(float(m['format']['duration'])-15.167)<.1
r=subprocess.run([str(B/'ffmpeg.exe'),'-hide_banner','-i',str(out),'-af','loudnorm=I=-16:TP=-1.5:LRA=9:print_format=json','-f','null','-'],capture_output=True,check=True);(P/'final-loudness.txt').write_bytes(r.stderr)
for t in [0,1.5,2.5,6,8,10,13,14.8]:subprocess.run([str(B/'ffmpeg.exe'),'-v','error','-y','-ss',str(t),'-i',str(out),'-frames:v','1',str(P/'review'/f'final-{t}.jpg')],check=True)
subprocess.run([str(B/'ffmpeg.exe'),'-v','error','-y','-i',str(out),'-vf','fps=1/1.5,scale=270:480,tile=4x3','-frames:v','1',str(P/'final-contact.jpg')],check=True)
qc={'file':out.name,'duration':m['format']['duration'],'dimensions':[v['width'],v['height']],'fps':v['r_frame_rate'],'video_codec':v['codec_name'],'audio_codec':a['codec_name'],'bytes':out.stat().st_size,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'decode_errors':0,'type':'V9: experimental tracked wardrobe over supplied footage, light-to-field causality, hand-projected Iran outline.','wardrobe_status':'Prototype; geometric garment edges require visual review and can be imperfect in turns.'}
(P/'DELIVERY-QC.json').write_text(json.dumps(qc,indent=2),encoding='utf8');print(json.dumps(qc,indent=2))
