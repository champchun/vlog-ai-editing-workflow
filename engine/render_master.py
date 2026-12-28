"""After Gate B approval: rebuild the approved cut in 4K from originals, reuse the approved audio, verify.

Run from the repository root:  python3 -m engine.render_master projects/<project_id>
"""
import json,hashlib,subprocess,datetime,re,sys
from pathlib import Path
from engine.media_inventory import atomic_json,sha256
from engine.dji_color_probe import LUT_DIR
from engine.photo_develop import develop,profile
R=Path(sys.argv[1]);O=R/'project-output';S3=O/'stage3_output';T=R/'temp/render4k';T.mkdir(parents=True,exist_ok=True)
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
man=S3/'final_review_manifest.json';m=json.loads(man.read_text());review=S3/'final_review.mp4'
assert m['review_video_sha256']==sha256(review) and m['edit_decisions_sha256']==sha256(O/'stage1_output/edit_decisions.json')
ap=S3/'final_approval.json'
if not ap.exists() or json.loads(ap.read_text())['review_video_sha256']!=sha256(review):
    # Only for a real user approval given now; pass their exact words.
    assert len(sys.argv)>3 and sys.argv[2]=='--user-confirmation' and sys.argv[3].strip(),'Gate B needs the user: --user-confirmation "<their words>"'
    assert not ap.exists(),'Older approval exists for another revision; archive it first, never overwrite'
    atomic_json(ap,{'project_id':R.name,'final_review_manifest_sha256':sha256(man),'review_video_sha256':sha256(review),'decision':'APPROVED','actor':'user','approval_text':sys.argv[3],'approved_at':now(),'revision':m['revision']})
ed=json.loads((O/'stage1_output/edit_decisions.json').read_text())
rows={r['clip_id']:r for r in json.loads((O/'stage0a_output/inventory-r1/metadata_catalog.json').read_text())['sources'] if r['media_type'] in('video','photo')}
def frames(p):return int(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',str(p)],text=True).strip().strip(','))
names=re.findall(r"file '(.+)'",(R/'temp/render1080/list.txt').read_text());assert len(names)==len(ed['shots'])
FPS='60000/1001';parts=[];total=0
for x,n in zip(ed['shots'],names):
    assert n.startswith(x['shot_id']+'-')
    r=rows[x['clip_id']];N=2*frames(R/'temp/render1080'/n);total+=N
    fit='scale=3840:2160:force_original_aspect_ratio=decrease'
    tail=f'pad=3840:2160:(ow-iw)/2:(oh-ih)/2,setsar=1,fps={FPS},tpad=stop_mode=clone:stop_duration=1,format=p010le,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709'
    if x['media_type']=='photo':
        jpg=T/f"{x['label']}.jpg";develop(R,R/r['source_path'],jpg)
        cmd=['ffmpeg','-v','error','-y','-loop','1','-framerate',FPS,'-i',str(jpg),'-vf',f'{fit}:out_color_matrix=bt709:out_range=tv,{tail}']
    else:
        lut=(LUT_DIR/r['color_route']['lut_filename']).relative_to(Path.cwd())
        vf=f"scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=gbrpf32le,lut3d=file='{lut}':interp=tetrahedral,{fit}:out_color_matrix=bt709:out_range=tv,{tail}"
        cmd=['ffmpeg','-v','error','-y']+(['-noautorotate'] if x['rotation_deg'] else [])+['-ss',str(x['source_start']),'-i',str(R/r['source_path']),'-map','0:v:0','-vf',vf]
    cmd+=['-an','-c:v','hevc_videotoolbox','-profile:v','main10','-tag:v','hvc1','-b:v','50M','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv','-frames:v',str(N)]
    dst=T/f"{x['shot_id']}-{hashlib.sha256(json.dumps([cmd,r['source_sha256']]+([profile(R)] if x['media_type']=='photo' and profile(R) else [])).encode()).hexdigest()[:12]}.mov"
    if not dst.exists():
        tmp=T/f"_tmp_{x['shot_id']}.mov";subprocess.run(cmd+[str(tmp)],check=True);tmp.rename(dst)
    assert frames(dst)==N,(x['shot_id'],frames(dst),N)
    parts.append(dst);print(x['shot_id'],N,flush=True)
(T/'list.txt').write_text(''.join(f"file '{p.name}'\n" for p in parts))
final=S3/f'{R.name}_4K.mp4'
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(T/'list.txt'),'-i',str(review),'-map','0:v','-map','1:a','-c','copy','-tag:v','hvc1','-movflags','+faststart',str(final)],check=True)
def probe(p):return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)],text=True))
i=probe(final);v=next(s for s in i['streams'] if s['codec_type']=='video')
def ahash(p):return subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-map','0:a','-c','copy','-f','md5','-'],text=True).strip()
dec=subprocess.run(['ffmpeg','-v','error','-i',str(final),'-f','null','-'],capture_output=True,text=True)
st=T/'ssim.log'
subprocess.run(['ffmpeg','-v','error','-i',str(final),'-i',str(review),'-lavfi',f"[0:v]select='not(mod(n,2))',setpts=N*1001/30000/TB,scale=1920:1080,format=yuv420p[a];[1:v]setpts=N*1001/30000/TB,format=yuv420p[b];[a][b]ssim=stats_file={st.relative_to(Path.cwd()) if st.is_absolute() else st}",'-f','null','-'],check=True)
vals=[float(re.search(r'All:([\d.]+)',l).group(1)) for l in st.read_text().splitlines()]
win=[sum(vals[k:k+30])/len(vals[k:k+30]) for k in range(0,len(vals),30)]
chk={}
def c(n,ok,d):chk[n]={'status':'PASS' if ok else 'FAIL','detail':d}
c('video_spec',v['codec_name']=='hevc' and v['width']==3840 and v['height']==2160 and v['pix_fmt'].endswith('10le') and v['codec_tag_string']=='hvc1',[v['codec_name'],v['width'],v['pix_fmt'],v['avg_frame_rate']])
tags=[v.get(k) for k in('color_space','color_primaries','color_transfer','color_range')];c('color_tags',tags==['bt709','bt709','bt709','tv'],tags)
dur=float(i['format']['duration']);rd=float(probe(review)['format']['duration']);c('duration_matches_approved',abs(dur-rd)<0.1,[dur,rd])
c('audio_identical_to_approved',ahash(final)==ahash(review),'audio stream md5')
c('picture_matches_approved',min(win)>0.90,{'mean_ssim':round(sum(vals)/len(vals),4),'worst_1s_ssim':round(min(win),4),'worst_at_s':win.index(min(win)),'method':'frame-exact: every other 59.94 frame against approved 29.97 frame'})
c('decodes',dec.returncode==0 and not dec.stderr.strip(),dec.stderr[:200])
for n,why in (('audio_listening','Agent 未聽查（使用者已核准審片版）'),('playback_on_quicktime_iphone','未測')):chk[n]={'status':'NOT_VERIFIED','detail':why}
ov='FAIL' if any(k['status']=='FAIL' for k in chk.values()) else 'PASS_WITH_WARNINGS'
atomic_json(S3/'final_delivery_manifest.json',{'project_id':R.name,'final_video':str(final.relative_to(R)),'final_sha256':sha256(final),'final_approval_sha256':sha256(ap),'overall':ov,'checks':chk,'checked_at':now()})
if ov!='FAIL':atomic_json(O/'agent/job_state.json',{'project_id':R.name,'revision':7,'phase':'COMPLETE','active_tasks':[],'dependency_hashes':{'final_delivery_manifest':sha256(S3/'final_delivery_manifest.json')},'attempt':0,'last_error':None,'resume_token':None})
print(ov,{k:(x['status'],x['detail'] if x['status']!='NOT_VERIFIED' else '') for k,x in chk.items()},final.stat().st_size)
