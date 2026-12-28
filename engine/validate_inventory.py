"""Independent read-only inventory verification against actual source bytes."""
import argparse,hashlib,json,subprocess
from pathlib import Path

def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  while block:=f.read(4*1024*1024):h.update(block)
 return h.hexdigest()

def verify(project,catalog):
 root=Path(project).resolve(); p=Path(catalog); data=json.loads(p.read_text()); failures=[];counts={}; seen=[]
 source=(root/json.loads((root/'project.json').read_text())['source_directory']).resolve()
 actual={str(x.relative_to(root)) for x in source.rglob('*') if x.is_file() and not x.name.startswith('.')}
 rows=data['sources']
 if actual!={r['source_path'] for r in rows}:failures.append('Source coverage mismatch')
 for r in rows:
  path=(root/r['source_path']).resolve();path.relative_to(source)
  if digest(path)!=r['source_sha256']:failures.append('Content mismatch: '+r['filename'])
  if r['clip_id']!='src_'+r['source_sha256']:failures.append('Unstable ID: '+r['filename'])
  counts[r['media_type']]=counts.get(r['media_type'],0)+1
  if r['media_type']=='video':
   tags=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','format_tags','-of','json',str(path)]))['format'].get('tags',{})
   route=r['color_route'];gamma=tags.get('com.dji.camera.ColorGammaSxS');model=tags.get('com.dji.camera.CameraModel')
   if gamma!=route['color_profile'] or model!='PP-041':failures.append('Color mismatch: '+r['filename'])
   expected={'D-Log':'DJI OSMO Pocket 4P D-Log to Rec.709 V2.0 size33.cube','D-Log2':'DJI OSMO Pocket 4P D-Log2 to Rec.709 V1.0 size65.cube'}.get(gamma)
   if expected and (route['lut_filename']!=expected or digest(Path('process/stage-3-final-color-mix/assets/lut')/expected)!=route['lut_sha256']):failures.append('LUT mismatch: '+r['filename'])
  seen.append(r['source_path'])
 return {'scope':'Inventory bytes, coverage and original DJI gamma/LUT only; not full Stage 0A validation','catalog_sha256':digest(p),'counts':counts,'verified_sources':seen,'failures':failures,'overall':'FAIL' if failures or data['errors'] else 'PASS','not_verified':['ASR','visual semantics','LRF content pairing','actual timezone','rendering']}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('project');p.add_argument('catalog');p.add_argument('report');a=p.parse_args();r=verify(a.project,a.catalog)
 with Path(a.report).open('x') as f:json.dump(r,f,ensure_ascii=False,indent=2)
 print(json.dumps({k:v for k,v in r.items() if k!='verified_sources'},ensure_ascii=False));raise SystemExit(r['overall']=='FAIL')
