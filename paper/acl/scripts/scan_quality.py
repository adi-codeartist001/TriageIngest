"""Scan quality vs heavy-path evidence. gen_corpus.degrade() makes 30% of scans "poor" (100 dpi, stronger blur and noise)
but does not record it; the embedded image width tells them apart (827 px = 100 dpi, 1241 px = 150 dpi on A4).
Scanned tables: cal + test (OCR logs); scanned text: test. Writes paper/acl/results/scan_quality.json.
usage (repo root): PYTHONPATH=src:scripts:paper python paper/acl/scripts/scan_quality.py <workdir>"""
import sys, json, collections
sys.path.insert(0, 'paper/acl/scripts')
import acl_analyses as A, pipeline as P
w = sys.argv[1]; out = {}
st = collections.defaultdict(lambda: [0, 0, 0]); notab = [0, 0]
for u, qs, ocr in A.scan_table_items(w):
    poor = P._doc(u['path'])[u['page']].get_images()[0][2] < 1000; res, rec = A._heavy_scan_from_ocr(u, ocr[(6, True)]); h = P.local_hits(res, qs)
    s = st['Poor' if poor else 'Normal']; s[0] += 1; s[1] += sum(h); s[2] += len(qs)
    if not rec: notab[0] += 1; notab[1] += poor
for k, v in st.items(): out[f'sqTab{k}Pages'] = str(v[0]); out[f'sqTab{k}Ev'] = f'{100 * v[1] / v[2]:.1f}\\%'
out['sqNoTabPages'] = str(notab[0]); out['sqNoTabPoor'] = str(notab[1])
d = A.load_split('test', w); st = collections.defaultdict(lambda: [0, 0, 0]); area = {}
for i, u in enumerate(d['units']):
    if not u['kind'].startswith('scan'): continue
    pw = P._doc(u['path'])[u['page']].get_images()[0][2]; poor = pw < 1000; area[poor] = round(float(d['X'][i, A.F['img_area']]), 4)
    if u['kind'] == 'scan_text': s = st['Poor' if poor else 'Normal']; s[0] += 1; s[1] += int(d['L'][i, 2]); s[2] += len(u['qids'])
for k, v in st.items(): out[f'sqTxt{k}Pages'] = str(v[0]); out[f'sqTxt{k}Ev'] = f'{100 * v[1] / v[2]:.1f}\\%'
out['imgAreaNormal'] = f'{area[False]:.4f}'; out['imgAreaPoor'] = f'{area[True]:.4f}'
json.dump(out, open('paper/acl/results/scan_quality.json', 'w'), indent=1); print(out)
