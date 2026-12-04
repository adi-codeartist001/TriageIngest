"""Why routing at beta = 100% stays below heavy-everywhere: on the test split, list the questions heavy-everywhere finds and
routed ingestion misses, with the page type, the chosen path and the router's predicted gain for that page.
usage (repo root): PYTHONPATH=src:scripts:paper python paper/acl/scripts/saturation.py <workdir>"""
import sys, json, numpy as np
sys.path.insert(0, 'paper/acl/scripts')
import acl_analyses as A, pipeline as P
d = A.load_split('test', sys.argv[1]); st = A.paper_hits(); lv, Gp, Cp = A.paper_plan(d, st, 1.0)
H = st[('uniform_heavy', None)]['hits']; R = st[('page_rf', 1.0)]['hits']
page = {q: i for i, u in enumerate(d['units']) for q in u['qids']}; rows = []
for q in H:
    if H[q] and not R[q]:
        i = page[q]; u = d['units'][i]
        poor = u['kind'].startswith('scan') and P._doc(u['path'])[u['page']].get_images()[0][2] < 1000
        rows.append(dict(q=q, kind=u['kind'], path=['fast', 'medium', 'heavy'][lv[i]], pred_gain=float(max(Gp[i, 1], Gp[i, 2])), poor_scan=bool(poor)))
lowfloor = [r for r in rows if r['pred_gain'] < 0.1]; poor = [r for r in rows if r['poor_scan']]
out = dict(heavy_found=int(sum(H.values())), routed_found=int(sum(R.values())), lost=len(rows), lost_below_floor=len(lowfloor),
           lost_poor_scans=len(poor), floor_gain_min=min(r['pred_gain'] for r in lowfloor), floor_gain_max=max(r['pred_gain'] for r in lowfloor),
           other=len(rows) - len(lowfloor) - len(poor), rows=rows)
json.dump(out, open('paper/acl/results/saturation.json', 'w'), indent=1); print({k: v for k, v in out.items() if k != 'rows'})
