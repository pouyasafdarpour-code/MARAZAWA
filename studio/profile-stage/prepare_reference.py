from pathlib import Path
import os,subprocess,shutil
P=Path(__file__).resolve().parent
B=Path(os.environ['FFMPEG_BIN'])
(P/'review').mkdir(exist_ok=True)
for t in [0,2.5]:
 subprocess.run([str(B/'ffmpeg.exe'),'-v','error','-y','-ss',str(t),'-i',str(P/'assets/reference-visual.mp4'),'-frames:v','1',str(P/'review'/f'ref-{t}.png')],check=True)
shutil.copy2(P/'review/ref-0.png',P/'assets/reference-first.png')
