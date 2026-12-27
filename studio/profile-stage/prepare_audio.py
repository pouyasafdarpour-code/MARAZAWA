from pathlib import Path
import subprocess,json
P=Path(__file__).resolve().parent
import os
B=Path(os.environ['FFMPEG_BIN'])
D=15.167;speed=1.04
cuts=[(0,6.08),(11.5,16.08),(37.48,41.63)]
filters=[]
for i,(a,b) in enumerate(cuts):filters.append(f'[0:a]atrim=start={a}:end={b},asetpts=PTS-STARTPTS[a{i}]')
filters.append('[a0][a1][a2]concat=n=3:v=0:a=1,atempo=1.04,highpass=f=90,afftdn=nr=7:nf=-35,acompressor=threshold=0.16:ratio=2:attack=10:release=100,loudnorm=I=-16:TP=-1.5:LRA=9,apad,atrim=duration=15.167[out]')
subprocess.run([str(B/'ffmpeg.exe'),'-v','error','-y','-i',str(P/'assets/original.wav'),'-filter_complex',';'.join(filters),'-map','[out]','-ar','48000',str(P/'assets/narration-short.wav')],check=True)
mix='[1:a]atrim=duration=15.167,asetpts=PTS-STARTPTS,volume=0.60,afade=t=out:st=14.5:d=0.667[m];[0:a]asplit[v][key];[m][key]sidechaincompress=threshold=0.035:ratio=5:attack=6:release=160[duck];[v][duck]amix=inputs=2:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=9,apad,atrim=duration=15.167[out]'
subprocess.run([str(B/'ffmpeg.exe'),'-v','error','-y','-i',str(P/'assets/narration-short.wav'),'-i',str(P/'assets/music-edited.wav'),'-filter_complex',mix,'-map','[out]','-ac','2','-ar','48000',str(P/'assets/audio-master.wav')],check=True)
original=[(0,.88,'ایده بساز.'),(.88,2.72,'همون‌جا برای فروش بذارش.'),(2.72,4.28,'مارازاوا؛'),(4.28,6.08,'کارخانهٔ ایده‌پردازی.'),(11.5,13.24,'برنامهٔ درآمدزایی،'),(13.24,14.48,'وب‌سایت اختصاصی'),(14.48,16.08,'و نقشهٔ شروع رو بگیر.'),(37.48,38.84,'اول خودتو بساز،'),(38.84,39.88,'بعد ایرانو.'),(39.88,41.63,'شروع از لینک بایو.')]
caps=[];offset=0
for a,b in cuts:
 for x,y,t in original:
  if a<=x<b:caps.append(((offset+x-a)/speed,(offset+min(y,b)-a)/speed,t))
 offset+=b-a
def stamp(t):
 cs=round(t*100);return f'{cs//360000:01}:{cs//6000%60:02}:{cs//100%60:02}.{cs%100:02}'
ass='''[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Tahoma,48,&H00FFFFFF,&H00FFFFFF,&H70182018,&H70182018,-1,0,0,0,100,100,0,0,3,14,0,2,130,150,270,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
for a,b,t in caps:ass+=f'Dialogue: 0,{stamp(a)},{stamp(b)},Default,,0,0,0,,{{\\fad(45,45)}}{t}\n'
(P/'captions.ass').write_text(ass,encoding='utf-8-sig')
(P/'audio-edit.json').write_text(json.dumps({'duration':D,'speed':speed,'source_ranges':cuts,'captions':caps,'note':'Condensed teaser of supplied 03.wav; complete spoken phrases.'},ensure_ascii=False,indent=2),encoding='utf8')
print('Short narration and ducked mix prepared')
