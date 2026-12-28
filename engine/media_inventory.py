"""Read-only, content-addressed inventory. No editing or approval decisions."""
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import subprocess
from zoneinfo import ZoneInfo
from engine.dji_color_probe import probe as color_probe, LUT_DIR


def sha256(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda: f.read(8 * 1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def atomic_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')
    os.replace(tmp, path)


def command(args):
    r = subprocess.run(args, capture_output=True, text=True, timeout=120)
    if r.returncode:
        raise RuntimeError(r.stderr)
    return r.stdout


def timestamp_evidence(raw, display_zone):
    if not raw:
        return {'status': 'UNKNOWN', 'raw': raw}
    try:
        value = dt.datetime.fromisoformat(raw.replace('Z', '+00:00'))
        if value.tzinfo is None:
            return {'status': 'TIMEZONE_UNKNOWN', 'raw': raw}
        return {'status': 'CONTAINER_UTC', 'raw': raw,
                'utc': value.astimezone(dt.timezone.utc).isoformat(),
                'display': value.astimezone(ZoneInfo(display_zone)).isoformat(),
                'display_timezone': display_zone,
                'timezone_basis': 'Project display preference only; shooting location not established'}
    except ValueError:
        return {'status': 'INVALID', 'raw': raw}


def scan(root, output):
    root = Path(root).resolve(strict=True)
    output = Path(output)
    if output.exists():
        raise FileExistsError('Use a new revision; inventory cannot overwrite checked artifacts')
    config = json.loads((root / 'project.json').read_text())
    source = (root / config['source_directory']).resolve(strict=True)
    source.relative_to(root)
    rows, errors = [], []
    for path in sorted(source.rglob('*')):
        if not path.is_file() or path.name.startswith('.'):
            continue
        try:
            path.resolve().relative_to(source)
            before = path.stat()
            digest = sha256(path)
            metadata = json.loads(command(['exiftool', '-json', '-G1', '-s', '-FileType', '-MIMEType', '-ImageWidth', '-ImageHeight', '-time:all', str(path)]))[0]
            kind = metadata.get('File:FileType')
            row = {'clip_id': 'src_' + digest, 'source_sha256': digest,
                   'source_path': str(path.relative_to(root)), 'size': before.st_size,
                   'exiftool': metadata, 'filename': path.name}
            if kind in ('MP4', 'MOV') or path.suffix.lower() == '.lrf':
                raw = json.loads(command(['ffprobe', '-v', 'error', '-show_format', '-show_streams', '-of', 'json', str(path)]))
                videos = [s for s in raw['streams'] if s['codec_type'] == 'video' and not s.get('disposition', {}).get('attached_pic')]
                if not videos:
                    raise ValueError('No primary video stream')
                row.update(media_type='proxy_candidate' if path.suffix.lower() == '.lrf' else 'video',
                           ffprobe=raw, duration=float(videos[0].get('duration', raw['format']['duration'])),
                           primary_video=videos[0], audio_streams=[s for s in raw['streams'] if s['codec_type'] == 'audio'],
                           capture_time=timestamp_evidence(raw['format'].get('tags', {}).get('creation_time'), config['timezone']))
                if row['media_type'] == 'video':
                    row['color_route'] = color_probe(path)
                    lut = row['color_route'].get('lut_filename')
                    if lut:
                        row['color_route']['lut_sha256'] = sha256(LUT_DIR / lut)
            elif metadata.get('File:MIMEType', '').startswith('image/') or kind == 'DNG':
                row.update(media_type='photo', capture_time={'status':'TIMEZONE_UNKNOWN', 'raw':metadata.get('ExifIFD:DateTimeOriginal'), 'evidence':'exiftool time tags; no timezone inferred from folder'})
            else:
                row.update(media_type='unknown')
            after = path.stat()
            if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
                raise ValueError('Source changed during inventory')
            rows.append(row)
            print(path.name, row['media_type'], flush=True)
        except Exception as exc:
            errors.append({'source_path': str(path), 'error': str(exc)})
    manifest = {'schema_version':2, 'project_id':config['project_id'], 'sources':rows, 'errors':errors,
                'tools':{name:command([name, flag]).splitlines()[0] for name,flag in [('ffprobe','-version'),('exiftool','-ver')]},
                'limitations':['LRF pairing not validated; not counted as original clips','Container capture times are device-reported, not independently verified','Project folder date is not capture evidence']}
    atomic_json(output / 'metadata_catalog.json', manifest)
    atomic_json(output / 'media_manifest.json', {'project_id':config['project_id'], 'sources':[{k:r[k] for k in ('clip_id','source_sha256','source_path','media_type','size')} for r in rows], 'errors':errors})
    return manifest


if __name__ == '__main__':
    p=argparse.ArgumentParser(); p.add_argument('project'); p.add_argument('output'); a=p.parse_args()
    result=scan(a.project, a.output)
    raise SystemExit(bool(result['errors']))
