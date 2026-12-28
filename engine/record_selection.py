"""Turn the text exported by the review page into a draft, and into a Gate A approval only with the user's confirmation.

python3 -m engine.record_selection projects/<id> marks.txt [--user-confirmation "<their exact words>"]
"""
import argparse,datetime,json,re
from pathlib import Path
from engine.media_inventory import atomic_json,sha256

ROLE={'A':'A_ROLL','B':'B_ROLL','X':'SKIP'}
NAMES={'A-roll':'A','採用':'A','B-roll':'B','不要':'X','略過':'X'}
DEFAULT={'RECOMMEND':'A','OPTIONAL':'X','UNCERTAIN':'X','SKIP':'X'}

def parse(text,plan):
    """Return (marks for every source, notes). Unmarked sources follow the recommendation."""
    marks={s['label']:DEFAULT[s['tier']] for s in plan['sources']};notes={}
    for line in text.splitlines():
        match=re.match(r'\s*([VP]\d+)\s*[:：]\s*(A-roll|採用|B-roll|不要|略過)?\s*(.*)$',line)
        if not match:continue
        label,name,note=match.groups()
        if label not in marks:raise ValueError(f'Unknown source {label}')
        if name:marks[label]=NAMES[name]
        if note:notes[label]=note
    return marks,notes

def main(argv=None):
    p=argparse.ArgumentParser();p.add_argument('project');p.add_argument('marks');p.add_argument('--user-confirmation');a=p.parse_args(argv)
    root=Path(a.project);m=root/'project-output/stage0d_master_review'
    plan=json.loads((m/'selection_plan.json').read_text());marks,notes=parse(Path(a.marks).read_text(),plan)
    now=datetime.datetime.now(datetime.timezone.utc).isoformat();plan_hash=sha256(m/'selection_plan.json')
    atomic_json(m/'human_review_draft.json',{'selection_plan_sha256':plan_hash,'received_at':now,'status':'DRAFT_NOT_APPROVED','marks':marks,'notes':notes})
    if not (a.user_confirmation or '').strip():
        print('Draft saved; not approved.');return
    if notes:raise SystemExit(f'Notes need handling before approval: {notes}')
    ap=m/'selection_approval.json'
    if ap.exists():raise SystemExit('Approval exists; never overwrite')
    atomic_json(m/'human_review.json',{'selection_plan_sha256':plan_hash,'marks':marks,'confirmation_text':a.user_confirmation,'actor':'user'})
    selected=[]
    for s in plan['sources']:
        label=s['label'];mark=marks[label];allowed=[]
        if mark!='X':
            allowed=[[c['start'],c['end']] for c in plan['candidates'] if c['label']==label]
            if s['media_type']=='photo':allowed=[[0,0]]
            if not allowed:raise SystemExit(f'{label} was accepted but has no candidate range; add one and revise the plan')
        selected.append({'label':label,'clip_id':s['clip_id'],'source_sha256':s['source_sha256'],'role':ROLE[mark],'allowed_ranges':allowed,
                         'must_keep_ranges':[],'excluded_ranges':[] if mark!='X' else [[0,s.get('duration',0)]]})
    atomic_json(ap,{'project_id':root.name,'selection_plan_sha256':plan_hash,'human_review_sha256':sha256(m/'human_review.json'),
                    'media_manifest_sha256':plan['media_manifest_sha256'],'approved_selection':selected,'decision':'APPROVED','actor':'user','approved_at':now})
    print('Gate A approval recorded.')

if __name__=='__main__':main()
