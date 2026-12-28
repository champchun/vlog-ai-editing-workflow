"""Turn the text exported by the review page into a draft, and into a Gate A approval only with the user's confirmation.

python3 -m engine.record_selection projects/<id> marks.txt [--user-confirmation "<their exact words>"]
"""
import argparse,datetime,json,re
from pathlib import Path
from engine.media_inventory import atomic_json,sha256

ROLE={'A':'A_ROLL','B':'B_ROLL','X':'SKIP'}
NAMES={'A-roll':'A','採用':'A','B-roll':'B','不要':'X','略過':'X'}
DEFAULT={'RECOMMEND':'A','OPTIONAL':'X','UNCERTAIN':'X','SKIP':'X'}

def units(plan,label):
    """Markable ids of one source: its candidate segments, or the source itself."""
    return [c['candidate_id'] for c in plan.get('candidates',[]) if c['label']==label and 'candidate_id' in c and c.get('start') is not None] \
        if not label.startswith('P') else [label]

def parse(text,plan):
    """Return (marks per segment/photo, notes). "V01: ..." covers all its segments; unmarked follow the recommendation."""
    owned={s['label']:units(plan,s['label']) or [s['label']] for s in plan['sources']}
    marks={u:DEFAULT[s['tier']] for s in plan['sources'] for u in owned[s['label']]};notes={}
    lines=[]
    for line in text.splitlines():
        match=re.match(r'\s*([VP]\d+(?:-\d+)?)\s*[:：]\s*(A-roll|採用|B-roll|不要|略過)?\s*(.*)$',line)
        if match:lines.append(match.groups())
    # whole-source lines first, so a segment line wins whatever the order
    for key,name,note in sorted(lines,key=lambda x:'-' in x[0]):
        targets=owned.get(key) or ([key] if key in marks else None)
        if not targets:raise ValueError(f'Unknown source {key}')
        if name:
            for u in targets:marks[u]=NAMES[name]
        if note:notes[key]=note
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
        label=s['label'];ids=units(plan,label) or [label]
        segs={c.get('candidate_id'):[c['start'],c['end']] for c in plan['candidates'] if c['label']==label}
        chosen=[u for u in ids if marks[u]!='X']
        if s['media_type']=='photo':ranges=[[0,0,ROLE[marks[label]]]] if chosen else []
        else:
            if chosen and not segs:raise SystemExit(f'{label} was accepted but has no candidate range; add one and revise the plan')
            ranges=[segs[u]+[ROLE[marks[u]]] for u in chosen]
        role='SKIP' if not chosen else 'A_ROLL' if any(marks[u]=='A' for u in chosen) else 'B_ROLL'
        excluded=[[0,s.get('duration',0)]] if not chosen else [segs[u] for u in ids if u in segs and marks[u]=='X']
        selected.append({'label':label,'clip_id':s['clip_id'],'source_sha256':s['source_sha256'],'role':role,'allowed_ranges':[r[:2] for r in ranges],
                         'range_roles':ranges,'must_keep_ranges':[],'excluded_ranges':excluded})
    atomic_json(ap,{'project_id':root.name,'selection_plan_sha256':plan_hash,'human_review_sha256':sha256(m/'human_review.json'),
                    'media_manifest_sha256':plan['media_manifest_sha256'],'approved_selection':selected,'decision':'APPROVED','actor':'user','approved_at':now})
    print('Gate A approval recorded.')

if __name__=='__main__':main()
