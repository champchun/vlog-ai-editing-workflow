"""Local-only sampled pixel evidence through an installed Ollama vision model."""
import argparse,base64,json,math,subprocess,time,urllib.request
from pathlib import Path
from engine.media_inventory import atomic_json,sha256
from engine.dji_color_probe import LUT_DIR

ENDPOINT='http://127.0.0.1:11434/api/generate'

def memory():
 try:
  rows=subprocess.check_output(['ps','-axo','rss=,comm='],text=True).splitlines()
  values=[int(s.strip().split(None,1)[0]) for s in rows if 'ollama' in s.lower()]
  return sum(values)/1024**2 if values else None
 except Exception:return None

def request(model,images,prompt):
 payload={'model':model,'stream':False,'prompt':prompt,'images':[base64.b64encode(Path(p).read_bytes()).decode() for p in images],'options':{'num_ctx':4096,'num_predict':160,'temperature':0},'keep_alive':'5m'}
 req=urllib.request.Request(ENDPOINT,json.dumps(payload).encode(),{'Content-Type':'application/json'})
 with urllib.request.urlopen(req,timeout=180) as r:return json.load(r)

def unload(model):
 req=urllib.request.Request(ENDPOINT,json.dumps({'model':model,'keep_alive':0}).encode(),{'Content-Type':'application/json'})
 try:urllib.request.urlopen(req,timeout=30).close()
 except Exception:pass

def frame(root,row,t,dst):
 v=row['primary_video']; route=row['color_route']
 if route['action']=='BLOCKED':raise ValueError('Color route blocked')
 if v.get('color_space')!='bt709' or v.get('color_range')!='tv':raise ValueError('Unsupported input signal')
 filters=['scale=720:-2:in_color_matrix=bt709:in_range=tv:out_range=pc','format=gbrpf32le']
 if route['action']=='APPLY_OFFICIAL_LUT':
  lut=LUT_DIR/route['lut_filename']
  # Use repository-relative LUT paths so apostrophes in volume names are not filter syntax.
  lut=lut.relative_to(Path.cwd())
  filters.append(f"lut3d=file='{lut}':interp=tetrahedral")
 filters+=['format=rgb24']
 cmd=['ffmpeg','-v','error','-ss',str(t),'-i',str(root/row['source_path']),'-map',f"0:{v['index']}",'-frames:v','1','-vf',','.join(filters),'-y',str(dst)]
 subprocess.run(cmd,check=True,capture_output=True,timeout=90)
 if not dst.exists():raise ValueError('No decoded frame')
 return {'requested_time':t,'frame_path':str(dst.relative_to(root)),'frame_sha256':sha256(dst),'filter':','.join(filters),'lut_sha256':route.get('lut_sha256'),'timestamp_limit':'seek target; decoded PTS not independently extracted'}

def main(root,model):
 root=Path(root).resolve();inv=root/'project-output/stage0a_output/inventory-r1/metadata_catalog.json';rows=json.loads(inv.read_text())['sources']
 out=root/'project-output/stage0b_output/visual-r1';out.mkdir(parents=True,exist_ok=True)
 resource={'memory_limit_gb':8,'limit_mode':'advisory','max_parallel_jobs':1,'max_frames_per_request':2,'max_image_edge_px':720,'context_tokens':4096,'memory_monitoring':'RSS snapshot of Ollama processes; shared/GPU accounting limited','server_environment':'Existing server; parallel/load environment settings not changed','model':model}
 atomic_json(out/'resource_budget.json',resource)
 try:
  for row in rows:
   if row['media_type']!='video':continue
   dst=out/(row['clip_id']+'.json')
   if dst.exists():continue
   duration=row['duration']; count=max(3,math.ceil(duration/12)+1)
   last=max(0,min(duration*.95,duration-0.05));first=min(last,0.1);times=[round(first+i*(last-first)/(count-1),4) for i in range(count)]
   directory=root/'temp/visual-r1'/row['clip_id'];directory.mkdir(parents=True,exist_ok=True)
   result={'project_id':root.name,'clip_id':row['clip_id'],'source_sha256':row['source_sha256'],'model':model,'sample_mode':'uniform_at_most_12_seconds','frame_times':times,'batches':[],'status':'IN_PROGRESS','limitations':['Sampled frames only; gaps are unreviewed','No audio supplied to vision model','Local model descriptions are candidate evidence; no identities inferred','No continuous motion or complete event claim']}
   for i in range(0,len(times),2):
    checkpoint=directory/f'batch-{i}.json'
    if checkpoint.exists():result['batches'].append(json.loads(checkpoint.read_text()));continue
    before=memory()
    if before is not None and before>=8:raise RuntimeError(f'RESOURCE_BLOCKED: Ollama RSS {before:.2f} GiB')
    evidence=[frame(root,row,t,directory/f'{t:.4f}.png') for t in times[i:i+2]]
    prompt='Use at most 80 words total. Describe only directly visible content in these chronological frames from one video. Do not infer identity, family roles, location names, speech, emotions, or actions between frames. For each frame separately describe people, objects, environment and visible poses. Then mention visible differences. If unclear say unclear. Be specific and concise. Frame source seconds: '+str(times[i:i+2])
    started=time.time();raw=request(model,[root/e['frame_path'] for e in evidence],prompt);after=memory()
    batch={'evidence':evidence,'prompt':prompt,'response':raw['response'],'model':raw['model'],'elapsed_seconds':time.time()-started,'rss_before_gib':before,'rss_after_gib':after,'model_eval':{k:raw.get(k) for k in ('done','eval_count','total_duration')}}
    atomic_json(checkpoint,batch);result['batches'].append(batch)
    atomic_json(out/(row['clip_id']+'.progress.json'),result)
    print(row['filename'],i+len(evidence),'/',len(times),'RSS',after,flush=True)
    if after is not None and after>=8:raise RuntimeError(f'RESOURCE_BLOCKED: Ollama RSS {after:.2f} GiB')
   result['status']='SAMPLED_REVIEWED';atomic_json(dst,result)
 finally:unload(model)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('project');p.add_argument('--model',default='qwen2.5vl:7b');a=p.parse_args();main(a.project,a.model)
