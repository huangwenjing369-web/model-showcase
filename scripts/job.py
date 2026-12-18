"""Create an isolated job. Run prepare, serve and encode from the job's own folder."""
import argparse, json, os, shutil, subprocess, sys, hashlib, struct
from pathlib import Path
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
import re, time
HERE=Path(__file__).resolve().parent
PIN='b3b16e41ea033e3dd9870f9adcb0f5398d41d35a45d0f2dcc8ef5a4d3b245d40'
def init():
 p=argparse.ArgumentParser()
 p.add_argument('input',type=Path)
 p.add_argument('job',type=Path)
 p.add_argument('--daisy',action='store_true')
 a=p.parse_args(sys.argv[2:])
 source=a.input.resolve(strict=True)
 if source.suffix.lower()!='.blend':raise SystemExit('Expected .blend')
 if a.daisy and hashlib.sha256(source.read_bytes()).hexdigest()!='e56dc4d1c2161c008ad48373b6afba32226313a81f8a62d8f8dfd4557d556468':
  raise SystemExit('Different input. Use generic mode or adapt the Daisy template in a new job.')
 a.job.mkdir(parents=True,exist_ok=False)
 for name in ['job.py','cursor.html','panel.html']:
  shutil.copy2(HERE/name,a.job/name)
 if a.daisy:
  for name in ['motion.py','viewport.py']:shutil.copy2(HERE/'daisy'/name,a.job/name)
 else:shutil.copy2(HERE/'capture.py',a.job/'capture.py')
 (a.job/'project.json').write_text(json.dumps({'source':str(source),'daisy':a.daisy}),encoding='utf8')
 print(a.job.resolve())
def size(p):
 with p.open('rb') as f:
  data=f.read(24)
 if not data.startswith(b'\x89PNG\r\n\x1a\n'):raise ValueError(p)
 return struct.unpack('>II',data[16:])
def prepare():
 frames=[None];dims=None
 for f in range(1,505):
  stem=Path('viewport')/f'{f:04d}'
  data=json.loads(stem.with_suffix('.json').read_text(encoding='utf8'))
  width,height=size(stem.with_suffix('.png'))
  now=(width,height,data['bounds'])
  if (width,height)!=(data['width'],data['height']) or (dims and dims!=now):
   raise ValueError(f'Capture layout changed at {f}. Re-render mismatched frames at the original size.')
  dims=now
  def rect(q):return [round(v*(1494/height if j%2 else 2560/width),2) for j,v in enumerate(q)]
  if 'focus' in data:
   if not data['focus']:raise RuntimeError(f'Empty frame {f}')
   frame={'focus':[rect(q) for q in data['focus']]}
  else:
   frame={k:rect(q) for k,q in data.items() if k!='bounds' and isinstance(q,list) and len(q)==4}
   if '杏桃 / Face' not in frame:raise RuntimeError('Missing Daisy face')
  frames.append(frame)
 Path('coords.json').write_text(json.dumps(frames,ensure_ascii=False),encoding='utf8')
 Path('layout.json').write_text(json.dumps(dims))
 print('504 frames checked',dims)
def server():
 source=Path(os.environ.get('SWARM_JS',Path.home()/'.codex/tools/DhvanilPatel/swarm-cursors/swarm-rebuild/swarm.js'))
 if hashlib.sha256(source.read_bytes()).hexdigest()!=PIN:raise SystemExit('Expected DhvanilPatel/swarm-cursors eef4b5e38dcfe30064d5272d8ce5ee738d855f80')
 files={'/':Path('cursor.html'),'/chapter':Path('panel.html'),'/swarm.js':source,'/coords.json':Path('coords.json')}
 for p in files.values():p.resolve(strict=True)
 out=Path('layers');out.mkdir(exist_ok=False)
 class Handler(BaseHTTPRequestHandler):
  def log_message(self,*args):pass
  def do_GET(self):
   path=self.path.split('?')[0]
   if path not in files:return self.send_error(404)
   data=files[path].read_bytes()
   self.send_response(200);self.send_header('Cache-Control','no-store')
   self.send_header('Content-Type',{'/swarm.js':'text/javascript','/coords.json':'application/json'}.get(path,'text/html')+';charset=utf-8')
   self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
  def do_POST(self):
   if self.headers.get('Origin')!='http://127.0.0.1:'+str(self.server.server_port) or not re.fullmatch(r'/(?:c[0-9]{4}\.png|fx\.pcm)',self.path):return self.send_error(403)
   n=int(self.headers.get('Content-Length',0))
   if not 0<n<4000000:return self.send_error(400)
   data=self.rfile.read(n)
   if len(data)!=n:return self.send_error(400)
   (out/self.path[1:]).write_bytes(data);self.send_response(204);self.end_headers()
 with ThreadingHTTPServer(('127.0.0.1',0),Handler) as http:
  http.timeout=.5
  url='http://127.0.0.1:%d/'%http.server_port
  Path('url.txt').write_text(url);print(url,flush=True)
  deadline=time.monotonic()+600
  while time.monotonic()<deadline and not (out/'fx.pcm').exists() and not Path('stop.flag').exists():http.handle_request()
 print('Server stopped')
def encode():
 ff=shutil.which('ffmpeg')
 if not ff:
  import imageio_ffmpeg
  ff=imageio_ffmpeg.get_ffmpeg_exe()
 width,height,(x,y,rw,rh)=json.loads(Path('layout.json').read_text())
 for f in range(1,470):
  if size(Path('layers')/f'c{f:04d}.png')!=(1920,1120):raise ValueError(f)
 if Path('layers/fx.pcm').stat().st_size!=2880000:raise ValueError('Missing or incomplete audio')
 from fractions import Fraction
 parser=argparse.ArgumentParser()
 parser.add_argument('--seconds',type=Fraction,help='Exact requested duration in seconds, including the final hold')
 seconds=parser.parse_args(sys.argv[2:]).seconds
 if seconds is None:
  schedule=Path('schedule.json')
  count=len(json.loads(schedule.read_text(encoding='utf-8-sig'))) if schedule.is_file() else 64
  seconds=Fraction(min(20,12+round(count**0.5/2)))
 if seconds<=0:parser.error('--seconds must be positive')
 if width<=height:raise ValueError('Capture Blender in a landscape window')
 h=2*round(height*960/width)
 fps=str(528/seconds)
 output_frames=max(1,round(36*seconds))
 out_rate=str(output_frames/seconds)
 length=float(seconds)
 print(f'Landscape MP4, {length:g} seconds including hold',flush=True)
 tempo=float(Fraction(528,36)/seconds)
 audio=['atrim=duration=14.666667']
 while tempo>2:
  audio.append('atempo=2');tempo/=2
 while tempo<.5:
  audio.append('atempo=0.5');tempo*=2
 audio.extend([f'atempo={tempo:.12g}','apad',f'atrim=duration={length:.9f}',f'afade=t=out:st={length*21/22:.9f}:d={length/22:.9f}'])
 def run(*args):subprocess.run([ff,'-hide_banner','-loglevel','error','-n',*args],check=True)
 run('-framerate',fps,'-start_number','1','-i','viewport/%04d.png','-framerate',fps,'-start_number','1','-i','layers/c%04d.png','-f','s16le','-ar','48000','-ac','2','-i','layers/fx.pcm','-filter_complex',f'[0:v]scale=1920:{h}:flags=lanczos,setsar=1[base];[1:v]scale=1920:{h},setsar=1[fx];[base][fx]overlay=eof_action=pass:format=auto,tpad=stop=24:stop_mode=clone,fps={out_rate},format=yuv420p[v]','-map','[v]','-map','2:a','-af',','.join(audio),'-t',f'{length:.9f}','-c:v','libx264','-crf','15','-preset','veryfast','-pix_fmt','yuv420p','-movflags','+faststart','-c:a','aac','-b:a','192k','Showcase.mp4')
 run('-i','Showcase.mp4','-vf',f'fps={15/seconds},scale=450:-2,tile=3x5','-frames:v','1','-q:v','3','Showcase.jpg')
 run('-xerror','-i','Showcase.mp4','-f','null','-')
if __name__=='__main__':
 if sys.argv[1]=='init':init()
 else:
  os.chdir(HERE)
  if not Path('project.json').is_file():raise SystemExit('Run init first, then use the job copy')
  {'prepare':prepare,'serve':server,'encode':encode}[sys.argv[1]]()
