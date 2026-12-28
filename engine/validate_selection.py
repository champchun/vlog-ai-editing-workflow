"""Recalculate Gate A evidence and move the job to WAITING_SELECTION.

Run from the repository root:  python3 -m engine.validate_selection projects/<project_id>
"""
import json,datetime,sys
from pathlib import Path
from engine.media_inventory import atomic_json,sha256
R=Path(sys.argv[1]);O=R/'project-output';M=O/'stage0d_master_review'
plan=json.loads((M/'selection_plan.json').read_text())
rows=json.loads((O/'stage0a_output/inventory-r1/metadata_catalog.json').read_text())['sources']
real={r['clip_id']:r for r in rows if r['media_type'] in('video','photo')}
chk={}
def c(n,ok,d=''):chk[n]={'status':'PASS' if ok else 'FAIL','detail':d}
c('manifest_hash',plan['media_manifest_sha256']==sha256(O/'stage0a_output/inventory-r1/media_manifest.json'))
c('every_source_listed',{s['clip_id'] for s in plan['sources']}==set(real) and len(plan['sources'])==len(real),f"{len(plan['sources'])}/{len(real)}")
bad=[r['filename'] for r in real.values() if sha256(R/r['source_path'])!=r['source_sha256']]
c('source_bytes_unchanged',not bad,bad)
c('ranges_within_duration',all(0<=x['start']<x['end']<=real[x['clip_id']]['duration']+0.001 for x in plan['candidates']))
c('candidate_hashes',all(x['source_sha256']==real[x['clip_id']]['source_sha256'] for x in plan['candidates']))
c('candidate_has_sampled_frame',all(x['evidence']['frames'] for x in plan['candidates']),[x['candidate_id'] for x in plan['candidates'] if not x['evidence']['frames']])
p=plan['previews']
c('previews_present_and_timed',len(p)==sum(s['media_type']=='video' for s in plan['sources']) and all((R/x['path']).is_file() and abs(x['preview_duration']-x['source_duration'])<0.15 and sha256(R/x['path'])==x['sha256'] for x in p))
c('no_approval_fabricated',not (M/'selection_approval.json').exists())
for n,why in (('audio_listening','未聽查；轉錄僅為 ASR'),('continuous_video_review','只看抽樣影格'),('independent_reviewer','本報告由產生計畫的同一 Agent 以腳本重算，非獨立 Reviewer'),('place_and_people','未經使用者確認')):
    chk[n]={'status':'NOT_VERIFIED','detail':why}
overall='FAIL' if any(v['status']=='FAIL' for v in chk.values()) else 'PASS_WITH_WARNINGS'
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
atomic_json(M/'selection_qa_report.json',{'overall':overall,'selection_plan_sha256':sha256(M/'selection_plan.json'),'checked_at':now,'checks':chk})
print(overall,{k:v['status'] for k,v in chk.items()},[v['detail'] for v in chk.values() if v['status']=='FAIL'])
if overall!='FAIL':
    atomic_json(O/'agent/job_state.json',{'project_id':R.name,'revision':plan['revision'],'phase':'WAITING_SELECTION','active_tasks':[],'dependency_hashes':{'selection_plan':sha256(M/'selection_plan.json')},'attempt':0,'last_error':None,'resume_token':'gate_a_rev1'})
    with open(O/'agent/execution_log.jsonl','a') as f:
        f.write(json.dumps({'time':now,'action':'visual_review_selection_plan_previews','status':overall,'approval_created':False},ensure_ascii=False)+'\n')
