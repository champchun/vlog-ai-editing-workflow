"""Stage 1: validated edit decisions from project-output/agent/cuts.json, bound to the user approval.

Run from the repository root:  python3 -m engine.build_timeline projects/<project_id>
"""
import json,datetime,sys
from pathlib import Path
from engine.media_inventory import atomic_json,sha256
R=Path(sys.argv[1]);O=R/'project-output';M=O/'stage0d_master_review'
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
plan=json.loads((M/'selection_plan.json').read_text())
ap=M/'selection_approval.json'
assert ap.exists(),'No Gate A approval; run engine.record_selection after the user confirms'
src={s['label']:s for s in plan['sources']}
appr=json.loads(ap.read_text());picked={x['label']:x for x in appr['approved_selection']}
def role_of(l,a,b):  # role of the approved segment holding this cut
    return next((r for x,y,r in picked[l].get('range_roles',[]) if x-1e-3<=a and b<=y+1e-3),picked[l]['role'])
cuts=json.loads((O/'agent/cuts.json').read_text());CUTS=cuts['shots']  # [label, in, out, content]
shots=[];t=0.0
for k,(l,a,b,what) in enumerate(CUTS,1):
    s=src[l];d=round(b-a,3)
    shots.append({'shot_id':f'S{k:02d}','label':l,'clip_id':s['clip_id'],'source_sha256':s['source_sha256'],'media_type':s['media_type'],
      'role':role_of(l,a,b),'source_start':a,'source_end':b,'timeline_start':round(t,3),'timeline_end':round(t+d,3),'speed':1.0,
      'rotation_deg':s.get('preview_rotation_deg',0),'audio_strategy':'silence' if s['media_type']=='photo' else 'original','content':what})
    t+=d
S1=O/'stage1_output';S1.mkdir(exist_ok=True);h=sha256(ap)
atomic_json(S1/'edit_decisions.json',{'project_id':R.name,'selection_approval_sha256':h,'revision':1,'timeline_duration':round(t,3),'shots':shots})
atomic_json(S1/'story_plan.json',{'project_id':R.name,'selection_approval_sha256':h,'order':'chronological','events':plan['events'],'reference_duration_s':[180,360]})
used={x['label'] for x in shots}
atomic_json(S1/'coverage_gaps.json',{'project_id':R.name,'selection_approval_sha256':h,'approved_not_used':[x['label'] for x in appr['approved_selection'] if x['role']!='SKIP' and x['label'] not in used],
  'gaps':cuts.get('gaps',[])})
# independent recalculation from the approval, not from the builder's marks
allow={x['label']:x for x in appr['approved_selection']};chk={}
def c(n,ok,d=''):chk[n]={'status':'PASS' if ok else 'FAIL','detail':d}
c('approval_is_user',appr['actor']=='user' and appr['decision']=='APPROVED' and appr['selection_plan_sha256']==sha256(M/'selection_plan.json'))
c('within_allowed_ranges',all(allow[x['label']]['role']!='SKIP' and (x['media_type']=='photo' or any(a-1e-3<=x['source_start'] and x['source_end']<=b+1e-3 for a,b in allow[x['label']]['allowed_ranges'])) for x in shots),
  [x['shot_id'] for x in shots if x['media_type']!='photo' and not any(a-1e-3<=x['source_start'] and x['source_end']<=b+1e-3 for a,b in allow[x['label']]['allowed_ranges'])])
c('no_source_overlap',all(not(a['label']==b['label'] and a['source_start']<b['source_end'] and b['source_start']<a['source_end']) for i,a in enumerate(shots) for b in shots[i+1:]))
c('timeline_contiguous',all(abs(a['timeline_end']-b['timeline_start'])<0.01 for a,b in zip(shots,shots[1:])))
unused=[[l,a,b] for l,x in allow.items() if x['role']!='SKIP' for a,b in x['allowed_ranges']
        if not any(s['label']==l and (s['media_type']=='photo' or (s['source_start']<b and s['source_end']>a)) for s in shots)]
c('approved_all_used',not unused,unused)
chk['speech_integrity']={'status':'NOT_VERIFIED','detail':'cut points not auditioned; ASR only'}
ov='FAIL' if any(v['status']=='FAIL' for v in chk.values()) else 'PASS_WITH_WARNINGS'
hashes={'selection_approval_sha256':h,**{f'{n}_sha256':sha256(S1/f'{n}.json') for n in ('edit_decisions','story_plan','coverage_gaps')}}
atomic_json(S1/'stage1_validation_report.json',{'project_id':R.name,**hashes,'overall':ov,'checks':chk,'checked_at':now()})
(O/'stage1_review').mkdir(exist_ok=True)
atomic_json(O/'stage1_review/storyboard_validation_report.json',{'project_id':R.name,**hashes,'overall':ov,'checks':chk,'method':'script recalculation by the same agent; rendered boundary frames checked later','checked_at':now()})
(O/'stage2_output').mkdir(exist_ok=True)
atomic_json(O/'stage2_output/stage2_status.json',{'status':'SKIPPED_OPTIONAL','reason':'直接產出完整審片版','edit_decisions_sha256':hashes['edit_decisions_sha256']})
print(ov,len(shots),round(t,1),{k:v['status'] for k,v in chk.items()},[v['detail'] for v in chk.values() if v['status']=='FAIL'])
