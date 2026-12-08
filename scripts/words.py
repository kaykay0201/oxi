# Compares word positions between PDFs: per pair, max |dx| of matched words
# (same order, same text) and the words that moved most.
import sys, pymupdf
def words(p):
    d = pymupdf.open(p); w = [(x[4], x[0], x[1], x[2]) for x in d[0].get_text('words')]; d.close(); return w
for pair in sys.argv[1:]:
    a, b = pair.split(':')
    A, B = words(a), words(b)
    if [x[0] for x in A] != [x[0] for x in B]:
        print(pair, 'word lists differ', len(A), len(B)); continue
    moved = sorted(((abs(x[1] - y[1]), x[0], round(x[1], 2), round(y[1], 2)) for x, y in zip(A, B)), reverse=True)
    n = sum(1 for m in moved if m[0] > 0.05)
    print(f'{pair.split("/")[-1]}: {len(A)} words, {n} moved >0.05pt, max {moved[0][0]:.2f}pt;', [(m[1], m[2], m[3]) for m in moved[:4]])
