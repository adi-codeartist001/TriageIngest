"""Find the printed page number of every heading, figure and table caption in the rendered PDF.
usage: python3 paginate.py report.pdf report.labels.json pages.json"""
import json, re, subprocess, sys

pdf, labels, out = sys.argv[1:4]
L = json.load(open(labels))
n = int(re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', pdf], capture_output=True, text=True).stdout).group(1))
pages = [subprocess.run(['pdftotext', '-layout', '-f', str(i), '-l', str(i), pdf, '-'], capture_output=True, text=True).stdout for i in range(1, n + 1)]
norm = lambda s: re.sub(r'\s+', ' ', s).strip()
lines = [[norm(l) for l in p.splitlines() if l.strip()] for p in pages]

def roman(k):
    v = [(10, 'x'), (9, 'ix'), (5, 'v'), (4, 'iv'), (1, 'i')]; s = ''
    for a, r in v:
        while k >= a: s += r; k -= a
    return s

body = next(i for i, ls in enumerate(lines) if 'CHAPTER 1: INTRODUCTION' in ls)        # exact line, so the TOC entry (with dots) is skipped
P = {}
for key, title in [('Certificate', 'CERTIFICATE'), ('Declaration', 'DECLARATION'), ('Acknowledgement', 'ACKNOWLEDGEMENT'), ('Abstract', 'ABSTRACT'), ('Lists', 'LIST OF FIGURES')]:
    P['front:' + key] = roman(next(i for i, ls in enumerate(lines[:body]) if title in ls) + 1)
missing = []
def find(pred, key):
    for i in range(body, n):
        if any(pred(l) for l in lines[i]): P[key] = i - body + 1; return
    missing.append(key)
for h in L['heads'] + [{'lvl': 1, 'text': 'REFERENCES'}]:
    t = norm(h['text']); find((lambda l, t=t: l == t) if h['lvl'] > 1 or len(t) < 40 else (lambda l, t=t: len(l) >= 20 and t.startswith(l)), 'head:' + h['text'])
for f in L['figs']: find(lambda l, f=f: l.startswith(f"Figure {f['num']}:"), 'fig:' + f['num'])
for t in L['tabs']: find(lambda l, t=t: l.startswith(f"Table {t['num']}:"), 'tab:' + t['num'])
json.dump(P, open(out, 'w'), indent=1)
print(f'{n} pdf pages; front matter {body} pages; body+refs {n - body} pages; missing: {missing}')
