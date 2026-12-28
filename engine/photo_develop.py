"""DNG/照片轉 JPEG。project.json 有 photo_profile 時用 RawTherapee 套指定 DCP，否則沿用 sips。"""
import json,subprocess
from pathlib import Path
from engine.media_inventory import sha256

def profile(root):
    return json.loads((Path(root)/'project.json').read_text()).get('photo_profile')

def develop(root,src,dst,max_edge=None):
    # rawtherapee-cli 的啟動腳本會切換工作目錄，路徑必須是絕對路徑
    src,dst=Path(src).resolve(),Path(dst).resolve();p=profile(root)
    if not p or src.suffix.lower()!='.dng':
        size=['-Z',str(max_edge)] if max_edge else []
        subprocess.run(['sips','-s','format','jpeg','-s','formatOptions','95',*size,str(src),'--out',str(dst)],check=True,capture_output=True)
        return
    dcp=Path(p['dcp'])
    assert sha256(dcp)==p['sha256'],f'照片設定檔內容已改變：{dcp}'
    model=subprocess.check_output(['exiftool','-s3','-UniqueCameraModel',str(src)],text=True).strip()
    assert model==p['camera_model'],f'{src.name} 相機型號 {model!r} 與設定檔 {p["camera_model"]!r} 不符'
    # RawTherapee 不會自己套 DNG 的 BaselineExposure（Lightroom 會），這台相機暗處可到 +3 EV
    ev=float(subprocess.check_output(['exiftool','-s3','-n','-BaselineExposure',str(src)],text=True).strip() or 0)
    pp3=dst.with_suffix('.pp3')
    pp3.write_text(f'[Color Management]\nInputProfile=file:{dcp}\nToneCurve=true\nApplyLookTable=true\n'
                   'ApplyBaselineExposureOffset=true\nApplyHueSatMap=true\nDCPIlluminant=0\n'
                   f'WorkingProfile=ProPhoto\nOutputProfile=RTv4_sRGB\n[Exposure]\nAuto=false\nCompensation={ev}\n')
    dst.unlink(missing_ok=True)
    subprocess.run(['rawtherapee-cli','-o',str(dst),'-p',str(pp3),'-j95','-Y','-c',str(src)],check=True,capture_output=True)
    assert dst.exists(),f'RawTherapee 沒有輸出 {dst}'
    if max_edge:subprocess.run(['sips','-Z',str(max_edge),str(dst)],check=True,capture_output=True)
