import base64,io,os,subprocess,sys,tarfile,glob,shutil,time
W='/tmp/tibeb';OUT=os.environ.get('JOB_OUT','/tmp/out');os.makedirs(W,exist_ok=True);os.makedirs(OUT,exist_ok=True)
def sh(c,**e): subprocess.run(c,shell=True,check=True,cwd=W,env=dict(os.environ,**e))
parts=[f'part{i}.mp4' for i in range(3)]
assert all(os.path.exists(W+'/'+p) for p in parts),'missing part'
open(W+'/list.txt','w').write(''.join(f"file '{p}'\n" for p in parts))
base='ffmpeg -y -v error -f concat -safe 0 -i list.txt -i public/audio.m4a -c:a copy -pix_fmt yuv420p -movflags +faststart -shortest -b:v 16M -maxrate 20M -bufsize 32M '
try: sh(base+'-c:v h264_nvenc -preset p7 -tune hq full.mp4');print('encoder: GPU nvenc')
except Exception: sh(base+'-c:v libx264 -preset medium full.mp4');print('encoder: CPU')
sh('ffprobe -v error -show_entries stream=width,height:format=duration,size -of compact full.mp4')
sh(f'split -b 20M full.mp4 {OUT}/tibeb_4k.mp4.part_')
sh(sys.executable+' -m pip install -q openai-whisper')
import whisper
r=whisper.load_model('small.en').transcribe(W+'/full.mp4')
for s in r['segments']: print(f"{s['start']:.1f}-{s['end']:.1f} {s['text']}")
