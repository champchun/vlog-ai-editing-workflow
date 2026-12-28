"""Only when the user asks for music: mix it under the review audio as a new revision (optional 2nd argument: track).

Run from the repository root:  python3 -m engine.mix_bgm projects/<project_id>
"""
import json,re,shutil,subprocess,datetime,sys
from pathlib import Path
import numpy as np
from engine.media_inventory import atomic_json,sha256
# 加 --from <shot_id> 時只從該鏡頭配到片尾（例如最後的照片段），前面的原聲不加音樂
ARGS=sys.argv[1:];FROM=None
if '--from' in ARGS:
    i=ARGS.index('--from');FROM=ARGS[i+1];del ARGS[i:i+2]
R=Path(ARGS[0]);O=R/'project-output';S3=O/'stage3_output';T=R/'temp/render1080'
BGM=Path(ARGS[1] if len(ARGS)>1 else 'process/stage-3-final-color-mix/assets/bgm/2026-09-13_06_01_09.wav');SR=48000
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
# keep revision 1
r1=S3/'r1';r1.mkdir(exist_ok=True)
if not (r1/'final_review.mp4').exists():
    for n in ('final_review.mp4','final_review_labeled.mp4','final_review_manifest.json','finishing_plan.json','qc_report.json'):shutil.move(S3/n,r1/n)
def pcm(p):
    raw=subprocess.run(['ffmpeg','-v','error','-i',str(p),'-vn','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout
    return np.frombuffer(raw,np.float32).reshape(-1,2)
def loud(p):
    q=subprocess.run(['ffmpeg','-hide_banner','-i',str(p),'-vn','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr.split('Summary:')[-1]
    return float(re.search(r'I:\s+(-?[\d.]+)',q).group(1)),float(re.search(r'Peak:\s+(-?[\d.]+)',q).group(1))
voice=pcm(r1/'final_review.mp4');N=len(voice);music=pcm(BGM);X=3*SR
# loop with equal-power crossfade
ramp=np.linspace(0,np.pi/2,X)[:,None];loop=music.copy();loops=0
while len(loop)<N:
    loop=np.concatenate([loop[:-X],loop[-X:]*np.cos(ramp)+music[:X]*np.sin(ramp),music[X:]]);loops+=1
bgm=loop[:N].astype(np.float32)
base=-23.0;duck=-7.0;gain=10**((base-loud(BGM)[0])/20)
ed=json.loads((O/'stage1_output/edit_decisions.json').read_text())
start=0.0
if FROM:
    start=next(x['timeline_start'] for x in ed['shots'] if x['shot_id']==FROM);k=int(start*SR)
    bgm=np.concatenate([np.zeros((k,2),np.float32),bgm[:N-k]])
    base=-16.0;gain=10**((base-loud(BGM)[0])/20)  # 沒有人聲要讓，音樂本身就是主音量
# speech windows from ASR (unlistened), merged so the music does not pump
wins=[]
for x in ed['shots']:
    if x['media_type']!='video' or x['timeline_start']<start:continue
    a=json.loads((O/f"stage0a_output/audio-r1/{x['clip_id']}.json").read_text())
    for s in (a['streams'][0]['segments'] if a['streams'] else []):
        for w in s['words'] or [s]:
            lo,hi=max(w['start'],x['source_start']),min(w['end'],x['source_end'])
            if hi>lo:wins.append([x['timeline_start']+lo-x['source_start'],x['timeline_start']+min(hi,lo+2)-x['source_start']])
merged=[]
for a,b in sorted(wins):
    if merged and a-merged[-1][1]<3:merged[-1][1]=max(merged[-1][1],b)
    else:merged.append([a,b])
step=SR//100;t=np.arange(0,N,step)/SR;env=np.zeros(len(t))
for a,b in merged:  # 0.8 s down, 1.5 s back up
    shape=np.clip(np.minimum((t-(a-0.8))/0.8,((b+1.5)-t)/1.5),0,1);env=np.minimum(env,duck*shape)
g=10**(np.interp(np.arange(N)/SR,t,env)/20)*gain
k=int(start*SR);g[:k]=0;g[k:k+SR]*=np.linspace(0,1,SR);g[-4*SR:]*=np.linspace(1,0,4*SR)
mix=(voice+bgm*g[:,None]).astype(np.float32)
(T/'mix.f32').write_bytes(mix.tobytes())
final=S3/'final_review.mp4';inp=['-f','f32le','-ar',str(SR),'-ac','2','-i',str(T/'mix.f32')]
def mux(trim):
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(r1/'final_review.mp4'),*inp,'-map','0:v','-map','1:a','-c:v','copy','-af',f'volume={trim}dB,alimiter=limit=0.70:level=disabled',
                    '-c:a','aac','-b:a','256k','-ar',str(SR),'-movflags','+faststart',str(final)],check=True)
mux(0);I,TP=loud(final)
if abs(I+16)>0.5:mux(round(-16-I,2));I,TP=loud(final)
lab=S3/'final_review_labeled.mp4'
subprocess.run(['ffmpeg','-v','error','-y','-i',str(r1/'final_review_labeled.mp4'),'-i',str(final),'-map','0:v','-map','1:a','-c','copy','-movflags','+faststart',str(lab)],check=True)
fp=json.loads((r1/'finishing_plan.json').read_text())
fp.update(revision=2,audio=(f'original audio; BGM only from {FROM} ({start} s) to the end, 1 s fade in, 4 s fade out, master about -16 LUFS' if FROM else 'original audio plus BGM; BGM continuous, -7 dB under ASR speech (0.8 s down, 1.5 s up), master about -16 LUFS'),
  bgm={'file':str(BGM),'sha256':sha256(BGM),'rights':'user-designated track already used in this repository','requested_by':'user','from_shot':FROM,'start_s':start,'base_lufs':base,'duck_db':duck,'loops':loops,'crossfade_s':3,'auditioned':False,'speech_windows':[[round(a,2),round(b,2)] for a,b in merged]})
atomic_json(S3/'finishing_plan.json',fp)
info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(final)],text=True))
dur=float(info['format']['duration'])
dec=subprocess.run(['ffmpeg','-v','error','-i',str(final),'-f','null','-'],capture_output=True,text=True)
def vhash(p):return subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-map','0:v','-c','copy','-f','md5','-'],text=True).strip()
chk={}
def c(n,ok,d):chk[n]={'status':'PASS' if ok else 'FAIL','detail':d}
c('picture_identical_to_r1',vhash(final)==vhash(r1/'final_review.mp4'),'video stream md5')
c('duration',abs(dur-ed['timeline_duration'])<0.5,dur);c('decodes',dec.returncode==0 and not dec.stderr.strip(),dec.stderr[:200]);c('loudness',-17<=I<=-15 and TP<=-1.0,{'I':I,'TP':TP})
for n,why in (('audio_listening','BGM 音量與壓低平順度未聽查'),('independent_reviewer','同一 Agent 以腳本量測')):chk[n]={'status':'NOT_VERIFIED','detail':why}
ov='FAIL' if any(k['status']=='FAIL' for k in chk.values()) else 'PASS_WITH_WARNINGS'
atomic_json(S3/'qc_report.json',{'overall':ov,'review_video_sha256':sha256(final),'checked_at':now,'checks':chk})
m=json.loads((r1/'final_review_manifest.json').read_text())
m.update(revision=2,finishing_plan_sha256=sha256(S3/'finishing_plan.json'),review_video_sha256=sha256(final),qc_report_sha256=sha256(S3/'qc_report.json'))
atomic_json(S3/'final_review_manifest.json',m)
p=R/'project.json';cfg=json.loads(p.read_text());cfg['bgm_enabled']=True;atomic_json(p,cfg)
if ov!='FAIL':atomic_json(O/'agent/job_state.json',{'project_id':R.name,'revision':5,'phase':'WAITING_FINAL','active_tasks':[],'dependency_hashes':{'final_review_manifest':sha256(S3/'final_review_manifest.json')},'attempt':0,'last_error':None,'resume_token':'gate_b_rev2'})
print(ov,I,TP,round(dur,1),'loops',loops,'ducks',len(merged),round(sum(b-a for a,b in merged)),{k:v['status'] for k,v in chk.items()})
