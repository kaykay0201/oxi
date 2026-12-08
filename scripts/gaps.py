import sys, pymupdf
for p in sys.argv[1:]:
    d = pymupdf.open(p); ws = d[0].get_text('words'); d.close()
    lines = {}
    for x0, y0, x1, y1, t, b, l, n in ws: lines.setdefault((b, l), []).append((x0, x1, t))
    out = []
    for k in sorted(lines):
        w = lines[k]
        out.append(' '.join(f'{a[2]}|{b[0]-a[1]:.2f}|' for a, b in zip(w, w[1:])) + ' ' + w[-1][2])
    print('==', p.split('/')[-2] + '/' + p.split('/')[-1]); print('\n'.join(out))
