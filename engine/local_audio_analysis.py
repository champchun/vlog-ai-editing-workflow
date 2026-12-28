"""Offline ASR evidence; never claims human or model listening review."""
import argparse,json,os,subprocess
from pathlib import Path
from faster_whisper import WhisperModel
from engine.media_inventory import atomic_json,sha256

def main(root):
 root=Path(root).resolve(); inv=root/'project-output/stage0a_output/inventory-r1/metadata_catalog.json'; rows=json.loads(inv.read_text())['sources']
 output=root/'project-output/stage0a_output/audio-r1'; output.mkdir(exist_ok=True)
 model=WhisperModel('small',device='cpu',compute_type='int8',local_files_only=True,cpu_threads=4)
 for row in rows:
  if row['media_type']!='video':continue
  dst=output/(row['clip_id']+'.json')
  if dst.exists():continue
  result={'clip_id':row['clip_id'],'source_sha256':row['source_sha256'],'audio_present':bool(row['audio_streams']),'audio_inspected':False,'model':'faster-whisper-small','device':'cpu','compute_type':'int8','language_setting':'auto','vad_parameters':{'min_silence_duration_ms':300,'speech_pad_ms':250},'streams':[],'limitations':['ASR evidence only; no listening review','Scores are uncalibrated; all text requires review before subtitle use']}
  for stream in row['audio_streams']:
   wav=root/'temp'/f"{row['clip_id']}-{stream['index']}.wav"
   subprocess.run(['ffmpeg','-v','error','-i',str(root/row['source_path']),'-map',f"0:{stream['index']}",'-ac','1','-ar','16000','-y',str(wav)],check=True)
   segments,info=model.transcribe(str(wav),vad_filter=True,vad_parameters=result['vad_parameters'],condition_on_previous_text=False,word_timestamps=True)
   items=[]
   for s in segments:
    items.append({'start':s.start,'end':s.end,'text':s.text,'avg_logprob':s.avg_logprob,'no_speech_prob':s.no_speech_prob,'compression_ratio':s.compression_ratio,'transcript_status':'uncertain','review_reason':'Automatic transcription; not listened to','words':[{'start':w.start,'end':w.end,'word':w.word,'probability':w.probability} for w in (s.words or [])]})
   result['streams'].append({'stream_index':stream['index'],'wav_sha256':sha256(wav),'language':info.language,'language_probability':info.language_probability,'duration':info.duration,'duration_after_vad':info.duration_after_vad,'segments':items})
  atomic_json(dst,result); print(row['filename'],sum(len(s['segments']) for s in result['streams']),flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('project');a=p.parse_args();main(a.project)
