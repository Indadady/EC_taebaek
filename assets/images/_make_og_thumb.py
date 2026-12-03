# -*- coding: utf-8 -*-
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parent
src_path = root / 'og-thumb-plain.jpg'
if not src_path.exists():
    # first run: keep current photo as plain source
    cur = root / 'og-thumb.jpg'
    Image.open(cur).convert('RGB').save(src_path, quality=92)

src = Image.open(src_path).convert('RGB')
W, H = 1200, 630
canvas = Image.new('RGB', (W, H), (8, 28, 68))

photo_w = int(W * 0.62)
pw, ph = src.size
scale = max(photo_w / pw, H / ph)
nw, nh = int(pw * scale), int(ph * scale)
photo = src.resize((nw, nh), Image.Resampling.LANCZOS)
left = max(0, (nw - photo_w) // 2 + 40)
top = max(0, (nh - H) // 2 - 20)
photo = photo.crop((left, top, left + photo_w, top + H))
canvas.paste(photo, (W - photo_w, 0))

overlay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
od = ImageDraw.Draw(overlay)
panel_w = int(W * 0.48)
for x in range(panel_w + 180):
    if x < panel_w - 40:
        a = 235
    else:
        t = (x - (panel_w - 40)) / 220.0
        a = int(235 * (1 - min(1.0, t)))
    od.line([(x, 0), (x, H)], fill=(0, 45, 107, a))
for x in range(0, 80):
    od.line([(x, 0), (x, H)], fill=(0, 30, 80, 40))
canvas = Image.alpha_composite(canvas.convert('RGBA'), overlay).convert('RGB')
draw = ImageDraw.Draw(canvas)

font_dir = Path(r'C:\Windows\Fonts')
noto = font_dir / 'NotoSansKR-VF.ttf'
malgun_b = font_dir / 'malgunbd.ttf'
malgun = font_dir / 'malgun.ttf'


def load(size, bold=False):
    try:
        return ImageFont.truetype(str(noto), size)
    except Exception:
        return ImageFont.truetype(str(malgun_b if bold else malgun), size)


title = load(58, True)
title2 = load(52, True)
badge_f = load(22, True)
body = load(26, False)
eng = load(28, True)
foot = load(22, False)

badge_text = '태백시 교육과 맞춤 제안'
bx, by = 56, 72
bb = draw.textbbox((0, 0), badge_text, font=badge_f)
bw, bh = bb[2] - bb[0] + 36, bb[3] - bb[1] + 20
draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=18, fill=(232, 93, 38))
draw.text((bx + 18, by + 8), badge_text, font=badge_f, fill=(255, 255, 255))

y = by + bh + 36
draw.text((56, y), '관내 초등', font=title, fill=(255, 255, 255))
y2 = y + 70
draw.text((56, y2), '통학형 영어몰입캠프', font=title2, fill=(125, 211, 252))
y3 = y2 + 74
draw.text((56, y3), 'Speak in Taebaek', font=eng, fill=(255, 255, 255))
y4 = y3 + 48
draw.text((56, y4), '숙박 없는 3일 Day Camp', font=body, fill=(226, 232, 240))
draw.text((56, y4 + 36), '원어민 소규모 분반 · 관내 시설', font=body, fill=(226, 232, 240))

logo = Image.open(root / 'tourmaker-logo.png').convert('RGBA')
lw = 150
lh = int(logo.height * (lw / logo.width))
logo = logo.resize((lw, lh), Image.Resampling.LANCZOS)
pixels = logo.load()
for yy in range(lh):
    for xx in range(lw):
        r, g, b, a = pixels[xx, yy]
        if a < 20:
            continue
        pixels[xx, yy] = (255, 255, 255, a)

ly = H - 78
canvas_rgba = canvas.convert('RGBA')
canvas_rgba.paste(logo, (56, ly - 6), logo)
draw = ImageDraw.Draw(canvas_rgba)
draw.text((56 + lw + 14, ly + 8), '㈜투어메이커 제안 · 큐비글로벌 협업', font=foot, fill=(186, 230, 253, 255))

out = canvas_rgba.convert('RGB')
out_path = root / 'og-thumb.jpg'
out.save(out_path, quality=90, optimize=True)
print('saved', out_path, out.size, out_path.stat().st_size)
