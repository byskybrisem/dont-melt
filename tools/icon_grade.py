# colder, brighter ice against warmer heat, so the icon still reads at 60 px. icon_grade.py <in.jpg> <out.png>
import sys; import numpy as np; from PIL import Image, ImageDraw, ImageFilter
im = Image.open(sys.argv[1]).convert('RGB'); a = np.asarray(im).astype(np.float32) / 255
m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((222, 268, 794, 852), 90, fill=255); k = np.asarray(m.filter(ImageFilter.GaussianBlur(16))).astype(np.float32)[..., None] / 255
l = a.mean(2, keepdims=True); ice = np.clip((l + (a - l) * .55) * np.array([1.12, 1.42, 1.72]) + np.array([0, .02, .05]), 0, 1); ice = ice + (ice - ice * ice) * (ice - .42) * 1.5
hot = a * np.array([1.16, 1.0, .86]); hot = hot + (hot - hot * hot) * (hot - .3) * .9; o = np.clip(hot * (1 - k) + ice * k, 0, 1)
Image.fromarray((o * 255).astype(np.uint8), 'RGB').save(sys.argv[2])
