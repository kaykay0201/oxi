# Renders a .docx to PDF with the oxidocs CLI under named env conditions, rasterises
# each PDF at 150 DPI with PyMuPDF (as tools/golden-test does) and prints:
#  - grayscale SSIM between the pairs asked for
#  - per condition, letters drawn over the letter after them inside one word
#    (a glyph box overlapping the next by more than 0.3pt) and holes inside a
#    word (more than 0.6pt between one glyph's advance and the next glyph).
# usage: measure.py BIN DOCX OUTDIR COND=ENV1,ENV2 ... -- PAIR_A:PAIR_B ...
import os, sys, subprocess, json
import pymupdf as fitz, numpy as np
from skimage.metrics import structural_similarity as ssim

binp, docx, outdir = sys.argv[1], sys.argv[2], sys.argv[3]
rest = sys.argv[4:]
sep = rest.index('--')
conds = [c.split('=', 1) for c in rest[:sep]]
pairs = [p.split(':') for p in rest[sep + 1:]]
os.makedirs(outdir, exist_ok=True)

FLAGS = ['OXI_S1171_DISABLE', 'OXI_CATALOG_DESIGN_WIDTH_DISABLE', 'OXI_TRACK_DESIGN_WIDTH_DISABLE',
         'OXI_RUNTIME_BEFORE_GDI_CELLS_DISABLE']
imgs, report = {}, {}
for name, envs in conds:
    env = {k: v for k, v in os.environ.items() if k not in FLAGS}
    for e in filter(None, envs.split(',')):
        env[e] = '1'
    pdf = os.path.join(outdir, name + '.pdf')
    r = subprocess.run([binp, docx, pdf], env=env, capture_output=True, text=True)
    if r.returncode != 0:
        print(name, 'FAILED', r.stderr[-500:]); sys.exit(1)
    doc = fitz.open(pdf)
    page = doc[0]
    pix = page.get_pixmap(matrix=fitz.Matrix(150 / 72, 150 / 72))
    png = os.path.join(outdir, name + '.png')
    pix.save(png)
    a = np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w, pix.n)[:, :, :3]
    imgs[name] = (a[:, :, 0] * 0.299 + a[:, :, 1] * 0.587 + a[:, :, 2] * 0.114).astype(np.float64)
    over = holes = 0
    worst = []
    for blk in page.get_text('rawdict')['blocks']:
        for line in blk.get('lines', []):
            chars = [ch for sp in line['spans'] for ch in sp['chars']]
            for p, q in zip(chars, chars[1:]):
                if p['c'].isspace() or q['c'].isspace():
                    continue
                gap = q['origin'][0] - p['bbox'][2]
                if gap < -0.3:
                    over += 1; worst.append((round(gap, 2), p['c'] + q['c']))
                elif gap > 0.6:
                    holes += 1; worst.append((round(gap, 2), p['c'] + q['c']))
    report[name] = {'overlaps': over, 'holes': holes, 'pages': len(doc),
                    'examples': sorted(worst, key=lambda w: -abs(w[0]))[:6]}
    doc.close()

for name in report:
    print(name, json.dumps(report[name], ensure_ascii=False))
for a, b in pairs:
    x, y = imgs[a], imgs[b]
    h, w = min(x.shape[0], y.shape[0]), min(x.shape[1], y.shape[1])
    print(f'SSIM {a} vs {b}: {ssim(x[:h, :w], y[:h, :w], data_range=255):.4f}')
