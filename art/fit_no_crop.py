#!/usr/bin/env python3
import os
import sys
import time
import json
import re
import requests
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ART_DIR = os.path.expanduser(os.environ.get('FRAME_ART_DIR', '~/Pictures/frame-art'))

Image.MAX_IMAGE_PIXELS = None

W, H = 3840, 2160
USB_DIR = os.path.expanduser(os.environ.get('FRAME_USB_DIR', '~/FrameArt/Masterpieces'))
ARCHIVE_DIR = os.path.join(ART_DIR, 'new-masters')
os.makedirs(USB_DIR, exist_ok=True)
os.makedirs(ARCHIVE_DIR, exist_ok=True)

COMMONS_API = "https://commons.wikimedia.org/w/api.php"
HEADERS = {'User-Agent': 'HermesFrameArtBot/1.0 (+https://github.com/YOURNAME/samsung-frame-hermes; you@example.com)'}

TITLE_FONT = ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf', 32)
SUB_FONT = ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf', 22)

def sanitize_filename(artist, title):
    text = f"{artist}_{title}".lower()
    text = re.sub(r'[^a-z0-9]+', '_', text).strip('_')
    return text[:64]

def find_commons_image_url(search_query, file_hint=None):
    params = {
        'action': 'query',
        'generator': 'search',
        'gsrsearch': search_query,
        'gsrnamespace': '6',
        'gsrlimit': '6',
        'prop': 'imageinfo',
        'iiprop': 'url|size',
        'iiurlwidth': '3840',
        'format': 'json'
    }
    try:
        r = requests.get(COMMONS_API, params=params, headers=HEADERS, timeout=15)
        if r.status_code != 200:
            return None
        data = r.json()
        pages = data.get('query', {}).get('pages', {})
        if not pages:
            return None

        candidates = []
        for pid, p in pages.items():
            title = p.get('title', '')
            imageinfo = p.get('imageinfo', [])
            if not imageinfo:
                continue
            info = imageinfo[0]
            width = info.get('width', 0)
            height = info.get('height', 0)
            thumburl = info.get('thumburl', '')
            url = info.get('url', '')

            if not title.lower().endswith(('.jpg', '.jpeg', '.png', '.tif', '.tiff')):
                continue

            max_dim = max(width, height)
            score = max_dim
            if file_hint and file_hint.lower() in title.lower():
                score += 50000

            chosen_url = thumburl if thumburl else url
            candidates.append((score, chosen_url, width, height, title))

        candidates.sort(key=lambda x: x[0], reverse=True)
        for cand in candidates:
            if cand[2] >= 1500 and cand[3] >= 1500:
                return cand[1]
        if candidates:
            return candidates[0][1]
    except Exception as e:
        print(f"    [API Error] {e}")
    return None

def download_image(url):
    try:
        r = requests.get(url, headers=HEADERS, timeout=45)
        if r.status_code == 200:
            from io import BytesIO
            img = Image.open(BytesIO(r.content))
            return img.convert('RGB')
    except Exception as e:
        print(f"    [Download Error] {e}")
    return None

def draw_placard(img, title_text, sub_text, x2=W-80, y2=H-70):
    draw = ImageDraw.Draw(img, 'RGBA')
    t_bbox = draw.textbbox((0, 0), title_text, font=TITLE_FONT)
    s_bbox = draw.textbbox((0, 0), sub_text, font=SUB_FONT)
    t_w = t_bbox[2] - t_bbox[0]
    s_w = s_bbox[2] - s_bbox[0]
    box_w = max(t_w, s_w) + 50
    box_h = (t_bbox[3] - t_bbox[1]) + (s_bbox[3] - s_bbox[1]) + 40

    x1, y1 = x2 - box_w, y2 - box_h

    # Translucent museum dark backing
    fill = (15, 15, 15, 160)
    outline = (255, 255, 255, 40)
    t_color = (245, 243, 235, 240)
    s_color = (205, 203, 195, 200)

    draw.rounded_rectangle([x1, y1, x2, y2], radius=10, fill=fill, outline=outline, width=1)

    t_x = x1 + (box_w - t_w) // 2
    t_y = y1 + 14
    s_x = x1 + (box_w - s_w) // 2
    s_y = t_y + (t_bbox[3] - t_bbox[1]) + 8

    draw.text((t_x, t_y), title_text, font=TITLE_FONT, fill=t_color)
    draw.text((s_x, s_y), sub_text, font=SUB_FONT, fill=s_color)

def process_artwork(orig, title, subtitle):
    orig_w, orig_h = orig.size
    aspect = orig_w / orig_h

    # Threshold: Wide paintings (>= 1.55, target 16:9 is 1.777)
    # If already native-wide, crop slightly to 16:9 while protecting heads/upper composition
    if 1.55 <= aspect <= 1.95:
        target_h = int(orig_w * 9 / 16)
        if target_h <= orig_h:
            # Slightly upper-weighted crop (30% from top rather than 50% dead center)
            # This preserves heads/skies/architecture
            diff = orig_h - target_h
            top = int(diff * 0.30)
            cropped = orig.crop((0, top, orig_w, top + target_h))
            img_4k = cropped.resize((W, H), Image.Resampling.LANCZOS)
        else:
            diff = orig_w - int(orig_h * 16 / 9)
            left = diff // 2
            cropped = orig.crop((left, 0, left + int(orig_h * 16 / 9), orig_h))
            img_4k = cropped.resize((W, H), Image.Resampling.LANCZOS)
    else:
        # Vertical, square, or panoramic works: Use Ambient Blurred Extension
        # 1. Height scaled to fit with margin (1960px high)
        margin_y = 100
        art_target_h = H - (margin_y * 2)
        scale = art_target_h / orig_h
        art_target_w = int(orig_w * scale)

        # If too wide (panoramas), scale by width instead
        if art_target_w > (W - 160):
            scale = (W - 160) / orig_w
            art_target_w = int(orig_w * scale)
            art_target_h = int(orig_h * scale)

        art_scaled = orig.resize((art_target_w, art_target_h), Image.Resampling.LANCZOS)
        art_x = (W - art_target_w) // 2
        art_y = (H - art_target_h) // 2

        # 2. Ambient background: blurred & darkened palette extension
        bg = orig.resize((W, H), Image.Resampling.BILINEAR).filter(ImageFilter.GaussianBlur(radius=80))
        bg_darkened = Image.new('RGB', (W, H), (0, 0, 0))
        bg = Image.blend(bg, bg_darkened, 0.45)

        # 3. Soft drop shadow border around artwork
        shadow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        sd = ImageDraw.Draw(shadow)
        sd.rectangle([art_x - 8, art_y - 8, art_x + art_target_w + 8, art_y + art_target_h + 8],
                     outline=(0, 0, 0, 150), width=6)
        sd.rectangle([art_x - 1, art_y - 1, art_x + art_target_w + 1, art_y + art_target_h + 1],
                     outline=(255, 255, 255, 35), width=1)

        img_4k = Image.alpha_composite(bg.convert('RGBA'), shadow).convert('RGB')
        img_4k.paste(art_scaled, (art_x, art_y))

    # Apply museum placard
    draw_placard(img_4k, title, subtitle)
    return img_4k

def main():
    target_count = 100

    # Load master list + supplemental list
    with open(os.path.join(ART_DIR, 'masterpieces_curated_100.json')) as f:
        masterpieces = json.load(f)
    if os.path.exists(os.path.join(ART_DIR, 'supplemental_masters.json')):
        with open(os.path.join(ART_DIR, 'supplemental_masters.json')) as f:
            supp = json.load(f)
        masterpieces.extend(supp)

    print(f"Total candidate masterpieces available: {len(masterpieces)}")
    print(f"Target count: {target_count}")

    completed = 0
    for i, m in enumerate(masterpieces):
        if completed >= target_count:
            break

        title = m['title']
        artist = m['artist']
        year = m['year']
        subtitle = f"{artist}, {year}"
        base_filename = sanitize_filename(artist, title) + ".jpg"

        usb_path = os.path.join(USB_DIR, base_filename)
        archive_path = os.path.join(ARCHIVE_DIR, base_filename)

        if os.path.exists(usb_path) and os.path.getsize(usb_path) > 500000:
            print(f"[{completed+1}/{target_count}] Already done: {base_filename}")
            completed += 1
            continue

        print(f"\n[{completed+1}/{target_count}] Searching: '{title}' by {artist}...")
        img_url = find_commons_image_url(m['search'], m.get('file_hint'))
        if not img_url:
            print(f"  -> No high-res image found for '{title}', skipping.")
            continue

        print(f"  -> Downloading...")
        raw_img = download_image(img_url)
        if not raw_img:
            print(f"  -> Download failed for '{title}', skipping.")
            continue

        orig_w, orig_h = raw_img.size
        aspect = orig_w / orig_h
        print(f"  -> Source: {orig_w}x{orig_h} (aspect: {aspect:.2f})")

        img_4k = process_artwork(raw_img, title, subtitle)

        # Save to both archive and USB
        img_4k.save(archive_path, quality=95)
        img_4k.save(usb_path, quality=95)

        size_mb = os.path.getsize(usb_path) / (1024 * 1024)
        print(f"  ✓ Processed & Saved ({size_mb:.2f} MB): {base_filename}")
        completed += 1
        time.sleep(0.3)

    print(f"\n==========================================")
    print(f"All done! Total 4K masterpieces deployed to USB: {completed}")
    print(f"Total files in {USB_DIR}: {len(os.listdir(USB_DIR))}")

if __name__ == '__main__':
    main()
