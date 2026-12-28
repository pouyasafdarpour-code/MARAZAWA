from pathlib import Path
import subprocess,json,hashlib,zipfile,shutil
P=Path(__file__).resolve().parent
import os
B=Path(os.environ['FFMPEG_BIN'])
V=P/'renders/MARAZAWA-V10-CARTOON-CLEAN.mp4'
subprocess.run([str(B/'ffmpeg.exe'),'-v','error','-y','-i',str(P/'renders/stage-background.mp4'),'-i',str(P/'assets/audio-master.wav'),'-map','0:v:0','-map','1:a:0','-af','apad,atrim=duration=15.2','-c:v','copy','-c:a','aac','-b:a','256k','-t','15.2','-movflags','+faststart',str(V)],check=True)
probe=subprocess.run([str(B/'ffprobe.exe'),'-v','error','-show_format','-show_streams','-of','json',str(V)],capture_output=True,check=True);m=json.loads(probe.stdout);(P/'final-probe.json').write_bytes(probe.stdout)
r=subprocess.run([str(B/'ffmpeg.exe'),'-v','error','-i',str(V),'-f','null','-'],capture_output=True);(P/'decode-errors.txt').write_bytes(r.stderr);assert r.returncode==0 and not r.stderr.strip()
video=next(s for s in m['streams'] if s['codec_type']=='video');audio=next(s for s in m['streams'] if s['codec_type']=='audio')
assert (video['width'],video['height'])==(1080,1920);assert video['r_frame_rate']=='30/1';assert video['codec_name']=='h264' and audio['codec_name']=='aac';assert abs(float(m['format']['duration'])-15.2)<.06
r=subprocess.run([str(B/'ffmpeg.exe'),'-hide_banner','-i',str(V),'-af','loudnorm=I=-16:TP=-1.5:LRA=9:print_format=json','-f','null','-'],capture_output=True,check=True);(P/'final-loudness.txt').write_bytes(r.stderr)
for t in [0,.5,1.4,2.85,3.8,6.5,9.5,10,10.5,11,11.8,14.4]:subprocess.run([str(B/'ffmpeg.exe'),'-v','error','-y','-ss',str(t),'-i',str(V),'-frames:v','1',str(P/'review'/f'final-{t}.jpg')],check=True)
subprocess.run([str(B/'ffmpeg.exe'),'-v','error','-y','-i',str(V),'-vf','fps=1/1.5,scale=270:480,tile=4x3','-frames:v','1',str(P/'final-contact.jpg')],check=True)
qc={'file':V.name,'duration':m['format']['duration'],'dimensions':[1080,1920],'fps':video['r_frame_rate'],'video_codec':video['codec_name'],'audio_codec':audio['codec_name'],'frames':video.get('nb_frames'),'bytes':V.stat().st_size,'sha256':hashlib.sha256(V.read_bytes()).hexdigest(),'decode_errors':0,'character':'Original continuous vector character, integrated wardrobe, no photographic masks or wardrobe replacement.','motion_qc':json.loads((P/'MOTION-QC.json').read_text())}
(P/'DELIVERY-QC.json').write_text(json.dumps(qc,indent=2),encoding='utf8');print(json.dumps(qc,indent=2))
