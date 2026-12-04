"""Shortcut check: low-resolution ("poor") scans differ from normal scans in the img_area feature only by a generator
artifact (0.9997 vs 0.9988). Neutralise it at test time (set every scan's img_area to the normal value) and re-plan.
usage (repo root): PYTHONPATH=src:scripts:paper python paper/acl/scripts/shortcut.py <workdir>"""
import sys, json, numpy as np
sys.path.insert(0, 'paper/acl/scripts')
import acl_analyses as A, pipeline as P, multiseed as M
from router import plan
d = A.load_split('test', sys.argv[1]); st = A.paper_hits(); ps = st['_meta']['path_sec']; rt = A.rf(); F = A.F
poor = np.array([u['kind'].startswith('scan') and P._doc(u['path'])[u['page']].get_images()[0][2] < 1000 for u in d['units']])
scan = np.array([u['kind'].startswith('scan') for u in d['units']])
X2 = d['X'].copy(); X2[scan, F['img_area']] = np.round(d['X'][scan & ~poor, F['img_area']][0], 6)
out = dict(n_scans=int(scan.sum()), n_poor=int(poor.sum()))
for bf in (0.15, 0.3, 0.45, 0.7):
    B = bf * (ps[2] - ps[0]); row = {}
    for name, X in (('as_trained', d['X']), ('artifact_hidden', X2)):
        G, C = rt.predict(X); lv = plan(G, C, B); h, _ = M.hits_for(d, lv, 0.0, True)
        row[name] = dict(recall=float(np.mean(list(h.values()))), poor_upgraded=int(sum(lv[i] == 2 for i in np.where(poor)[0])),
                         scans_upgraded=int(sum(lv[i] == 2 for i in np.where(scan)[0])), pred_heavy_gain_poor=float(G[poor, 2].mean()))
    out[f'beta_{bf}'] = row; print(bf, row, flush=True)
json.dump(out, open('paper/acl/results/shortcut.json', 'w'), indent=1)
