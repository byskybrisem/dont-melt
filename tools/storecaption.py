# caption over a store frame, in the game own typeface. Frames: node tests/look.mjs /tmp/st/x 3 level:33 cherry 62 (1320x2868), named 1.jpg to 5.jpg. Draft art.
import re, base64, io, sys; from fontTools.ttLib import TTFont; from fontTools.varLib.instancer import instantiateVariableFont; from PIL import Image, ImageDraw, ImageFont, ImageFilter
css = open('src/font.css').read(); fonts = []
for b in re.findall(r'base64,([A-Za-z0-9+/=]+)', css): f = TTFont(io.BytesIO(base64.b64decode(b))); f = instantiateVariableFont(f, {'wght': 800}) if 'fvar' in f else f; f.flavor = None; o = io.BytesIO(); f.save(o); fonts.append((set(f.getBestCmap()), o.getvalue()))
def pick(ch, size): return ImageFont.truetype(io.BytesIO(next((d for m, d in fonts if ord(ch) in m), fonts[0][1])), size)
T = {'tr': ['Sıcak mutfakta\nbir buz küpüsün', 'Alevlerden kaç', 'Beş mutfak,\nkırk bölüm', 'İçinde ne donmuş?', 'Erimeden\ndondurucuya ulaş'], 'en': ['You are an ice cube\nin a hot kitchen', 'Dodge the flames', 'Five kitchens,\nforty levels', 'What is frozen\ninside?', 'Reach the freezer\nbefore you melt']}
S = 150
for lang, caps in T.items():
    for i, cap in enumerate(caps):
        im = Image.open(f'/tmp/st/{i+1}.jpg').convert('RGB'); W, H = im.size; sh = Image.new('L', im.size, 0); d0 = ImageDraw.Draw(sh)
        for y in range(900): d0.line((0, y, W, y), fill=int(190 * (1 - y / 900) ** 1.1))
        im.paste((5, 3, 2), (0, 0), sh); lay = Image.new('L', im.size, 0); d = ImageDraw.Draw(lay); cache = {}
        for n, line in enumerate(cap.split('\n')):
            run = [(c, cache.setdefault(c, pick(c, S))) for c in line]; x = (W - sum(f.getlength(c) for c, f in run)) / 2
            for c, f in run: d.text((x, 190 + n * 165 + S), c, font=f, fill=255, anchor='ls'); x += f.getlength(c)
        glow = lay.filter(ImageFilter.GaussianBlur(22)).point(lambda v: v // 2); im.paste((0, 0, 0), (0, 6), glow); im.paste((240, 250, 255), (0, 0), lay); im.save(f'store/taslak-ekran/{lang}-{i+1}.jpg', quality=88)
