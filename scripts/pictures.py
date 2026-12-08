# For each picture the PDF draws: crop the 150 DPI render at the picture's rect,
# scale the source image to that size (alpha over white) and report SSIM + mean |diff|.
import sys, pymupdf, numpy as np
from PIL import Image
from skimage.metrics import structural_similarity as ssim
pdf, srcs = sys.argv[1], sys.argv[2:]
d = pymupdf.open(pdf); page = d[0]
z = 150 / 72
pix = page.get_pixmap(matrix=pymupdf.Matrix(z, z))
img = Image.frombytes('RGB', (pix.w, pix.h), pix.samples)
rects = sorted([i['bbox'] for i in page.get_image_info()], key=lambda r: r[0])
print(pdf.split('/')[-1], len(rects), 'pictures')
for r, s in zip(rects, srcs):
    box = tuple(int(round(v * z)) for v in r)
    got = np.asarray(img.crop(box).convert('L'), np.float64)
    src = Image.open(s).convert('RGBA'); bg = Image.new('RGBA', src.size, 'white'); bg.alpha_composite(src)
    want = np.asarray(bg.convert('L').resize((box[2] - box[0], box[3] - box[1]), Image.BILINEAR), np.float64)
    print(f'  {s.split("/")[-1]:15s} SSIM {ssim(got, want, data_range=255):.3f}  mean|diff| {np.abs(got - want).mean():6.1f}')
