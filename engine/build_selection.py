"""Gate A: selection plan, LUT previews and list review page from project-output/agent/picks.json.

Run from the repository root:  python3 -m engine.build_selection projects/<project_id>
"""
import json,hashlib,subprocess,datetime,html,sys
from pathlib import Path
from engine.media_inventory import atomic_json,sha256
from engine.dji_color_probe import LUT_DIR

ROOT=Path(sys.argv[1]); OUT=ROOT/'project-output'
MD=OUT/'stage0d_master_review'; PV=MD/'previews'; PV.mkdir(parents=True,exist_ok=True)
INV=OUT/'stage0a_output/inventory-r1'
rows=json.loads((INV/'metadata_catalog.json').read_text())['sources']
videos=sorted([r for r in rows if r['media_type']=='video'],key=lambda r:r['filename'])
photos=sorted([r for r in rows if r['media_type']=='photo'],key=lambda r:r['filename'])
proxies={Path(r['source_path']).stem:r for r in rows if r['media_type']=='proxy_candidate'}
picks=json.loads((OUT/'agent/picks.json').read_text())  # written after actually reviewing the footage
R,O,U,S='RECOMMEND','OPTIONAL','UNCERTAIN','SKIP'
ROTATE={int(k):v for k,v in picks['rotate'].items()};EVENTS=picks['events']
PICK={int(k):v for k,v in picks['clips'].items()};PHOTO={int(k):v for k,v in picks['photos'].items()}
assert len(PICK)==len(videos) and len(PHOTO)==len(photos),'picks.json must cover every video and photo'
audio={r['clip_id']:json.loads((OUT/f"stage0a_output/audio-r1/{r['clip_id']}.json").read_text()) for r in videos}
vis={r['clip_id']:json.loads((OUT/f"stage0b_output/visual-r1/{r['clip_id']}.json").read_text()) for r in videos}
cands=[];skip=[];unsure=[];sources=[]
for n,r in enumerate(videos,1):
    tier,ranges,note=PICK[n]; cid=r['clip_id']; dur=r['duration']
    ev=next(e for e,_,m in EVENTS if n in m)
    frames=[e for b in vis[cid]['batches'] for e in b['evidence']]
    segs=audio[cid]['streams'][0]['segments'] if audio[cid]['streams'] else []
    for k,(a,b,why) in enumerate(ranges,1):
        cands.append({'candidate_id':f'V{n:02d}-{k}','label':f'V{n:02d}','tier':tier,'event_id':ev,'clip_id':cid,'source_sha256':r['source_sha256'],
          'start':a,'end':min(b,round(dur,3)),'reason':why,
          'evidence':{'frames':[f['frame_path'] for f in frames if a<=f['requested_time']<=b],
                      'asr_unlistened':[{'start':s['start'],'end':s['end'],'text':s['text']} for s in segs if s['start']<b and s['end']>a],
                      'visual_review':'Claude viewed sampled frames; gaps unreviewed'}})
    if tier==S: skip.append({'clip_id':cid,'label':f'V{n:02d}','source_sha256':r['source_sha256'],'reason':note})
    if tier==U: unsure.append({'clip_id':cid,'label':f'V{n:02d}','source_sha256':r['source_sha256'],'reason':note})
    sources.append({'label':f'V{n:02d}','clip_id':cid,'source_sha256':r['source_sha256'],'filename':r['filename'],'media_type':'video','duration':dur,
                    'tier':tier,'event_id':ev,'note':note,'audio_listened':False,'preview_rotation_deg':ROTATE.get(n,('',0))[1]})
for n,r in enumerate(photos,1):
    tier,why=PHOTO[n]
    sources.append({'label':f'P{n:02d}','clip_id':r['clip_id'],'source_sha256':r['source_sha256'],'filename':r['filename'],'media_type':'photo','tier':tier,'note':why})
# previews: LRF proxy when its duration matches, else original
def dur_of(p):
    return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(p)],text=True))
prev=[]
for n,r in enumerate(videos,1):
    dst=PV/f'V{n:02d}.mp4'
    lrf=proxies.get(Path(r['source_path']).stem); src=ROOT/r['source_path']; used='original'
    if lrf and abs(dur_of(ROOT/lrf['source_path'])-r['duration'])<0.1: src=ROOT/lrf['source_path']; used='lrf'
    route=r['color_route']; lut=(LUT_DIR/route['lut_filename']).relative_to(Path.cwd())
    vf=["scale=960:-2:in_color_matrix=bt709:in_range=tv:out_range=pc","format=gbrpf32le",f"lut3d=file='{lut}':interp=tetrahedral"]
    if n in ROTATE: vf.append(ROTATE[n][0])
    vf+=["scale=w=960:h=540:force_original_aspect_ratio=decrease:force_divisible_by=2:out_color_matrix=bt709:out_range=tv","format=yuv420p"]
    if not dst.exists():
        tmp=PV/f'_tmp_V{n:02d}.mp4'
        subprocess.run(['ffmpeg','-v','error','-y','-f','mov','-i',str(src),'-map','0:v:0','-map','0:a:0?','-vf',','.join(vf),
          '-c:v','h264_videotoolbox','-b:v','2500k','-c:a','aac','-b:a','128k','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart',str(tmp)],check=True)
        tmp.rename(dst)
    prev.append({'label':f'V{n:02d}','path':str(dst.relative_to(ROOT)),'from':used,'source_duration':r['duration'],'preview_duration':dur_of(dst),'sha256':sha256(dst)})
    print(n,used,flush=True)
(PV/'photos').mkdir(exist_ok=True)
for n,r in enumerate(photos,1):
    subprocess.run(['sips','-s','format','jpeg','-Z','960',str(ROOT/r['source_path']),'--out',str(PV/'photos'/f'P{n:02d}.jpg')],check=True,capture_output=True)
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
plan={'project_id':ROOT.name,'schema_version':2,'revision':1,'created_at':now,'media_manifest_sha256':sha256(INV/'media_manifest.json'),
  'events':[{'event_id':e,'summary':t,'clips':[f'V{i:02d}' for i in m],'place':None} for e,t,m in EVENTS],
  'place_candidate':picks.get('place_candidate'),
  'candidates':cands,'suggested_skip':skip,'uncertain':unsure,'sources':sources,'previews':prev}
atomic_json(MD/'selection_plan.json',plan)
# review page
TN={R:'推薦',O:'可選',U:'待確認',S:'建議略過'}
def esc(s):return html.escape(str(s))
cards=[]
for e,title,m in EVENTS:
    cards.append(f'<h2>{e} {esc(title)}</h2>')
    for s in [x for x in sources if x['media_type']=='video' and x['event_id']==e]:
        l=s['label']
        rs=''.join(f'<button onclick="play(\'{l}\',{c["start"]},{c["end"]})">▶ {c["start"]:g}–{c["end"]:g}s</button> {esc(c["reason"])}<br>' for c in cands if c['label']==l)
        cards.append(card(l,s) if False else f'<section><b>{l}</b> <span class="t {s["tier"]}">{TN[s["tier"]]}</span> {s["duration"]:.1f}s<video id="{l}" src="previews/{l}.mp4" controls preload="metadata"></video>{rs}<small>{esc(s["note"])}</small><br>'
          f'<select data-l="{l}"><option value="">照建議</option><option>採用</option><option>B-roll</option><option>略過</option></select> <input data-n="{l}" placeholder="例：只要 3-12 秒、必留"></section>')
cards.append('<h2>照片</h2>')
for s in sources:
    if s['media_type']!='photo':continue
    l=s['label']
    cards.append(f'<section><b>{l}</b> <span class="t {s["tier"]}">{TN[s["tier"]]}</span><img src="previews/photos/{l}.jpg"><small>{esc(s["note"])}</small><br><select data-l="{l}"><option value="">照建議</option><option>採用</option><option>略過</option></select></section>')
page='''<!doctype html><meta charset="utf-8"><title>選片確認</title><style>body{font-family:-apple-system,sans-serif;max-width:720px;margin:24px auto;padding:0 12px;line-height:1.6}video,img{width:100%;display:block;margin:6px 0}section{border-top:1px solid #ccc;padding:14px 0}.t{padding:1px 8px;border-radius:9px;background:#eee}.RECOMMEND{background:#cdeccd}.UNCERTAIN{background:#ffe7a8}textarea{width:100%;height:160px}</style>
<h1>Gate A 選片</h1><p>預覽已套 LUT。沒改的項目代表照建議。看完按最下面的按鈕，把文字貼回對話並寫「確認選片」。聲音 AI 沒有聽過。</p>
'''+''.join(cards)+'''<h2>匯出</h2><button onclick="out()">產生我的修改</button><textarea id="o"></textarea><script>
function play(i,a,b){const v=document.getElementById(i);v.currentTime=a;v.play();v.ontimeupdate=()=>{if(v.currentTime>=b){v.pause();v.ontimeupdate=null}}}
function out(){const r=[];document.querySelectorAll('select').forEach(s=>{const l=s.dataset.l,n=document.querySelector('[data-n="'+l+'"]'),t=n?n.value.trim():'';if(s.value||t)r.push(l+': '+s.value+' '+t)});document.getElementById('o').value='選片計畫 rev1\\n'+(r.join('\\n')||'（全部照建議）')}
</script>'''
(MD/'master_review.html').write_text(page)
rec=sum(c['end']-c['start'] for c in cands if c['tier']==R);opt=sum(c['end']-c['start'] for c in cands if c['tier']==O)
print('recommend_seconds',round(rec),'optional',round(opt))
