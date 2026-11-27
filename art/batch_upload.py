import os
import glob
import time
import json
from samsungtvws import SamsungTVWS
ART_DIR = os.path.expanduser(os.environ.get('FRAME_ART_DIR', '~/Pictures/frame-art'))

TOKEN_FILE = os.path.expanduser(os.environ.get('FRAME_TOKEN_FILE', '~/.config/samsungtvws/token.txt'))
TV_HOST = os.environ.get('FRAME_HOST', 'XXX.XXX.X.X')
CAPTIONED_DIR = os.path.join(ART_DIR, 'captioned')
PROGRESS_FILE = os.path.join(ART_DIR, 'captioned_uploaded.json')

files = sorted(glob.glob(os.path.join(CAPTIONED_DIR, '*.jpg')))
print(f"Total files: {len(files)}")

uploaded = {}
if os.path.exists(PROGRESS_FILE):
    try:
        with open(PROGRESS_FILE, 'r') as f:
            uploaded = json.load(f)
    except Exception:
        uploaded = {}

for idx, filepath in enumerate(files, 1):
    fname = os.path.basename(filepath)
    if fname in uploaded:
        print(f"[{idx}/{len(files)}] Already uploaded: {fname} -> {uploaded[fname]}")
        continue
    
    with open(filepath, 'rb') as f:
        data = f.read()
    
    success = False
    for attempt in range(3):
        try:
            tv = SamsungTVWS(host=TV_HOST, port=8002, token_file=TOKEN_FILE, timeout=30)
            art = tv.art()
            res = art.upload(data, file_type='JPEG', matte='none')
            cid = res if isinstance(res, str) else res.get('content_id')
            uploaded[fname] = cid
            with open(PROGRESS_FILE, 'w') as f:
                json.dump(uploaded, f, indent=2)
            print(f"[{idx}/{len(files)}] Uploaded {fname} -> {cid}")
            art.close()
            success = True
            time.sleep(1)
            break
        except Exception as e:
            print(f"[{idx}/{len(files)}] Error on {fname} (attempt {attempt+1}): {e}")
            time.sleep(3)
    
    if not success:
        print(f"FAILED to upload {fname} after 3 attempts.")

print(f"Done. Total uploaded: {len(uploaded)}/{len(files)}")

# Set slideshow rotation
try:
    tv = SamsungTVWS(host=TV_HOST, port=8002, token_file=TOKEN_FILE, timeout=30)
    art = tv.art()
    art.set_slideshow_status(duration=60, type=True, category=2)
    print("Slideshow configured successfully.")
    art.close()
except Exception as e:
    print(f"Failed to set slideshow: {e}")
