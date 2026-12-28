"""Gate B 1080p review video from originals (LUT only), labelled copy and QC.

Run from the repository root:  python3 -m engine.render_review projects/<project_id>
"""
import json,hashlib,subprocess,datetime,re,sys
from pathlib import Path
from engine.media_inventory import atomic_json,sha256
from engine.dji_color_probe import LUT_DIR
from engine.photo_develop import develop,profile
R=Path(sys.argv[1]);O=R/'project-output';S1=O/'stage1_output';S3=O/'stage3_output';S3.mkdir(exist_ok=True)
T=R/'temp/render1080';T.mkdir(parents=True,exist_ok=True)
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
rep=json.loads((S1/'stage1_validation_report.json').read_text())
assert rep['overall']!='FAIL' and rep['edit_decisions_sha256']==sha256(S1/'edit_decisions.json')
ed=json.loads((S1/'edit_decisions.json').read_text())
rows={r['clip_id']:r for r in json.loads((O/'stage0a_output/inventory-r1/metadata_catalog.json').read_text())['sources'] if r['media_type'] in('video','photo')}
FPS='30000/1001'
def run(c): subprocess.run(c,check=True)
def finishing_shot(x):
    r=rows[x['clip_id']]
    if x['media_type']=='photo': return {'shot_id':x['shot_id'],'input':'DNG via RawTherapee + DCP' if profile(R) else 'DNG via sips','dcp':profile(R),'lut':None}
    q=r['color_route'];assert q['action']=='APPLY_OFFICIAL_LUT'
    return {'shot_id':x['shot_id'],'lut':q['lut_filename'],'lut_sha256':q['lut_sha256'],'ignore_display_matrix':bool(x['rotation_deg']),'audio_stream':'0:a:0'}
fp={'project_id':R.name,'edit_decisions_sha256':sha256(S1/'edit_decisions.json'),'color':'official technical LUT only; no creative grade','input_signal':'bt709 matrix, limited range',
    'output':{'size':'1920x1080','fps':FPS,'codec':'h264_videotoolbox 12M','purpose':'low-resolution Gate B preview; 4K master to be rebuilt from originals after approval','color':'bt709 limited','audio':'AAC 48k stereo 256k'},
    'audio':'original only; 30 ms edge fades; two-pass linear loudness to -16 LUFS / -1.5 dBTP','bgm':None,'shots':[finishing_shot(x) for x in ed['shots']]}
atomic_json(S3/'finishing_plan.json',fp)
parts=[]
for x in ed['shots']:
    r=rows[x['clip_id']];d=round(x['source_end']-x['source_start'],3)
    enc=['-c:v','h264_videotoolbox','-b:v','12M','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv','-c:a','pcm_s16le','-ar','48000','-ac','2','-t',str(d)]
    fit='scale=1920:1080:force_original_aspect_ratio=decrease'
    tail=f'pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1,fps={FPS},format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709'
    if x['media_type']=='photo':
        jpg=T/f"{x['label']}.jpg";develop(R,R/r['source_path'],jpg)
        cmd=['ffmpeg','-v','error','-y','-loop','1','-framerate',FPS,'-i',str(jpg),'-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-vf',f'{fit}:out_color_matrix=bt709:out_range=tv,{tail}']
    else:
        lut=(LUT_DIR/r['color_route']['lut_filename']).relative_to(Path.cwd())
        vf=f"scale=1920:-2:in_color_matrix=bt709:in_range=tv:out_range=pc,format=gbrpf32le,lut3d=file='{lut}':interp=tetrahedral,{fit}:force_divisible_by=2:out_color_matrix=bt709:out_range=tv,{tail}"
        cmd=['ffmpeg','-v','error','-y']+(['-noautorotate'] if x['rotation_deg'] else [])+['-ss',str(x['source_start']),'-i',str(R/r['source_path']),'-map','0:v:0','-map','0:a:0','-vf',vf,
             '-af',f'aresample=48000,afade=t=in:d=0.03,afade=t=out:st={d-0.03}:d=0.03,apad']
    cmd+=enc
    key=hashlib.sha256(json.dumps([cmd,r['source_sha256']]+([profile(R)] if x['media_type']=='photo' and profile(R) else [])).encode()).hexdigest()[:12]
    dst=T/f"{x['shot_id']}-{key}.mov"
    if not dst.exists():
        tmp=T/f"_tmp_{x['shot_id']}.mov";run(cmd+[str(tmp)]);tmp.rename(dst)
    parts.append(dst);print(x['shot_id'],x['label'],flush=True)
(T/'list.txt').write_text(''.join(f"file '{p.name}'\n" for p in parts))
joined=T/'joined.mov';run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(T/'list.txt'),'-c','copy',str(joined)])
def loud(extra):
    p=subprocess.run(['ffmpeg','-hide_banner','-i',str(joined),'-vn','-af',f'loudnorm=I=-16:TP=-1.5:LRA=20{extra}:print_format=json','-f','null','-'],capture_output=True,text=True,check=True)
    return json.loads(re.findall(r'\{[^{}]*"input_i"[^{}]*\}',p.stderr)[-1])
m=loud('')
extra=f":measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true"
final=S3/'final_review.mp4'
run(['ffmpeg','-v','error','-y','-i',str(joined),'-map','0:v','-map','0:a','-c:v','copy','-af',f'loudnorm=I=-16:TP=-1.5:LRA=20{extra},aresample=48000','-c:a','aac','-b:a','256k','-movflags','+faststart',str(final)])
# labelled copy for feedback only
draw=[]
for x in ed['shots']:
    draw.append(f"drawtext=fontfile=/System/Library/Fonts/Helvetica.ttc:text='{x['shot_id']}  {x['label']}':x=30:y=30:fontsize=48:fontcolor=white:box=1:boxcolor=black@0.6:boxborderw=12:enable='between(t,{x['timeline_start']},{x['timeline_end']-0.001})'")
draw.append("drawtext=fontfile=/System/Library/Fonts/Helvetica.ttc:text='%{pts\\:hms}':x=30:y=100:fontsize=34:fontcolor=white:box=1:boxcolor=black@0.6:boxborderw=8")
lab=S3/'final_review_labeled.mp4'
run(['ffmpeg','-v','error','-y','-i',str(final),'-vf','scale=1920:1080,fps=30000/1001,'+','.join(draw),'-c:v','h264_videotoolbox','-b:v','8M','-c:a','copy','-movflags','+faststart',str(lab)])
# checks
info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(final)],text=True))
v=next(s for s in info['streams'] if s['codec_type']=='video');a=next(s for s in info['streams'] if s['codec_type']=='audio')
dec=subprocess.run(['ffmpeg','-v','error','-i',str(final),'-f','null','-'],capture_output=True,text=True)
q=subprocess.run(['ffmpeg','-hide_banner','-i',str(final),'-vn','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr.split('Summary:')[-1]
I=float(re.search(r'I:\s+(-?[\d.]+)',q).group(1));TP=float(re.search(r'Peak:\s+(-?[\d.]+)',q).group(1))
chk={}
def c(n,ok,d):chk[n]={'status':'PASS' if ok else 'FAIL','detail':d}
dur=float(info['format']['duration'])
c('duration',abs(dur-ed['timeline_duration'])<0.5,[dur,ed['timeline_duration']])
c('video_spec',v['codec_name']=='h264' and v['width']==1920 and v['height']==1080,[v['codec_name'],v['width'],v['pix_fmt']])
c('color_tags',[v.get('color_space'),v.get('color_primaries'),v.get('color_transfer'),v.get('color_range')]==['bt709','bt709','bt709','tv'],[v.get('color_space'),v.get('color_primaries'),v.get('color_transfer'),v.get('color_range')])
c('audio_spec',a['codec_name']=='aac' and a['sample_rate']=='48000',[a['codec_name'],a['sample_rate']])
c('decodes',dec.returncode==0 and not dec.stderr.strip(),dec.stderr[:300])
c('loudness',-18<=I<=-14 and TP<=-1.0,{'I':I,'TP':TP})
for n,why in (('audio_listening','未聽查，對話清晰度與同步未驗證'),('playback_on_quicktime_iphone','未測'),('independent_reviewer','同一 Agent 以腳本量測')):chk[n]={'status':'NOT_VERIFIED','detail':why}
ov='FAIL' if any(k['status']=='FAIL' for k in chk.values()) else 'PASS_WITH_WARNINGS'
atomic_json(S3/'qc_report.json',{'overall':ov,'review_video_sha256':sha256(final),'checked_at':now(),'checks':chk})
atomic_json(S3/'final_review_manifest.json',{'project_id':R.name,'revision':1,'selection_approval_sha256':sha256(O/'stage0d_master_review/selection_approval.json'),
  **{f'{n}_sha256':sha256(S1/f'{n}.json') for n in('edit_decisions','story_plan','coverage_gaps')},'finishing_plan_sha256':sha256(S3/'finishing_plan.json'),
  'review_video':'project-output/stage3_output/final_review.mp4','review_video_sha256':sha256(final),'qc_report_sha256':sha256(S3/'qc_report.json'),'spec':{'duration':dur,'size':'1920x1080','fps':FPS}})
# mid-shot frames for visual check
for k,x in enumerate(ed['shots']):
    run(['ffmpeg','-v','error','-y','-ss',str((x['timeline_start']+x['timeline_end'])/2),'-i',str(lab),'-frames:v','1','-vf','scale=400:-2',str(T/f'mid{k:02d}.png')])
run(['ffmpeg','-v','error','-y','-i',str(T/'mid%02d.png'),'-vf',f'tile=4x{(len(ed['shots'])+3)//4}','-frames:v','1',str(T/'mid_sheet.png')])
if ov!='FAIL': atomic_json(O/'agent/job_state.json',{'project_id':R.name,'revision':1,'phase':'WAITING_FINAL','active_tasks':[],'dependency_hashes':{'final_review_manifest':sha256(S3/'final_review_manifest.json')},'attempt':0,'last_error':None,'resume_token':'gate_b_rev1'})
print(ov,{k:(x['status'],x['detail'] if x['status']=='FAIL' else '') for k,x in chk.items()},I,TP,dur)
