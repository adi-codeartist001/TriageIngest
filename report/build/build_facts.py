"""Collect every number used in the project report into facts.json, each read from its source file.
Run from anywhere:  python3 build_facts.py <repo_root> <out.json>
Sources:
  paper/ieee/numbers.tex                -> synthetic 4-split results used in the papers (key prefix 'syn.')
  results/tables/answer_eval.csv        -> LLM answer accuracy (synthetic test split)
  results/tables/extraction_quality.csv -> CER / TEDS / parse F1 (synthetic test split)
  results/tables/embedding_comparison_test.csv -> MiniLM vs LSA
  results/real/real/summary.csv, questions.csv, pages.csv -> real dev split (OHR-Bench)
  IMPROVEMENT_LOG.md                    -> steps 1-3 (numbers copied by hand, see IMPROVE below)
  results/real/real2, real3 (+ _<ablation>), results/retrieval/*.csv -> held-out splits and every ablation, recomputed here with the same
                                        document bootstrap as the development numbers (step 7 finished 2026-12-05; opened only after it)
"""
import csv, json, re, sys, random, collections, pathlib

ROOT = pathlib.Path(sys.argv[1]); OUT = sys.argv[2]
F = {}

# ---------- synthetic (paper numbers) ----------
t = (ROOT / 'paper/ieee/numbers.tex').read_text()
for k, v in re.findall(r'\\csname tv@([A-Za-z0-9]+)\\endcsname\{(.*)\}\s*$', t, re.M):
    v = v.replace('{,}', ',').replace('\\%', '%').replace('$', '').replace('^{*}', '*').replace('~', ' ').replace('\\_', '_')
    F['syn.' + k] = v

# ---------- LLM answers ----------
for r in csv.DictReader(open(ROOT / 'results/tables/answer_eval.csv')):
    c = r['config']
    F[f'llm.{c}.n'] = r['n_questions']
    for k in ('evidence_retrieved', 'em', 'f1', 'abstain', 'faithful', 'hallucinated', 'reader_acc_given_evidence'):
        F[f'llm.{c}.{k}'] = f"{100 * float(r[k]):.1f}%"
    F[f'llm.{c}.sec'] = f"{float(r['extraction_sec']):.1f}"
    F['llm.model'] = r['model']

# ---------- extraction quality ----------
for r in csv.DictReader(open(ROOT / 'results/tables/extraction_quality.csv')):
    kk = r['kind'].replace(' (normal 150 dpi)', '_normal').replace(' (poor 100 dpi)', '_poor')
    F[f'eq.{kk}.pages'] = r['pages']
    for m in ('parse_f1', 'cer', 'teds'):
        if r[m] != '': F[f'eq.{kk}.{r["path"]}.{m}'] = f"{float(r[m]):.3f}"

# ---------- embeddings ----------
for r in csv.DictReader(open(ROOT / 'results/tables/embedding_comparison_test.csv')):
    v = {'dense LSA': 'lsa', 'dense MiniLM': 'minilm', 'bm25+tfidf+graph (production)': 'prod',
         'production + LSA': 'prod_lsa', 'production + MiniLM': 'prod_minilm'}[r['variant']]
    F[f'emb.{v}.recall5'] = f"{float(r['recall5']):.3f}"; F[f'emb.{v}.mrr10'] = f"{float(r['mrr10']):.3f}"

# ---------- real dev split ----------
R = ROOT / 'results/real/real'
S = list(csv.DictReader(open(R / 'summary.csv')))
def row(setup, router='-', budget=''):
    for r in S:
        if r['setup'] == setup and r['router'] == router and r['budget'] == budget: return r
    raise KeyError((setup, router, budget))
real_rows = {'fast': ('fast_everywhere', '-', ''), 'medium': ('medium_everywhere', '-', ''), 'heavy': ('heavy_everywhere', '-', ''),
             'docrule': ('doc_rule', '-', ''), 'page15': ('page_routed', 'real', '0.15'), 'page30': ('page_routed', 'real', '0.3'),
             'doc15': ('doc_routed', 'real', '0.15'), 'doc30': ('doc_routed', 'real', '0.3'), 'rand15': ('random_pages', '-', '0.15'),
             'rand30': ('random_pages', '-', '0.3'), 'oracle30': ('oracle', 'real', '0.3'), 'oracle15': ('oracle', 'real', '0.15'),
             'synpage30': ('page_routed', 'synthetic', '0.3')}
for k, a in real_rows.items():
    r = row(*a)
    F[f'real.{k}.recall'] = f"{float(r['recall']):.3f}"; F[f'real.{k}.sec'] = f"{float(r['sec']):.1f}"
    F[f'real.{k}.heavy_pct'] = f"{float(r['pct_heavy']):.1f}%"
    if r['regret_vs_oracle']: F[f'real.{k}.regret'] = f"{float(r['regret_vs_oracle']):.3f}"
Q = list(csv.DictReader(open(R / 'questions.csv'))); P = list(csv.DictReader(open(R / 'pages.csv')))
F['real.test.q'] = str(len(Q)); F['real.test.docs'] = str(len({q['doc'] for q in Q})); F['real.test.pages'] = str(len(P))
F['real.test.notext_pages'] = str(sum(1 for p in P if float(p['has_text']) == 0))
F['real.domains'] = str(len({q['domain'] for q in Q}))
pg = {(p['doc'], int(p['page'])): p for p in P}
notext_q = [q for q in Q if float(pg[(q['doc'], int(q['page']))]['has_text']) == 0]
F['real.notext.q'] = str(len(notext_q))
F['real.notext.q_pages'] = str(sum(1 for p in P if int(p['questions']) > 0 and float(p['has_text']) == 0))
for c, k in (('found_fast_everywhere', 'fast'), ('found_heavy_everywhere', 'heavy'), ('found_routed@0.3', 'page30')):
    F[f'real.notext.{k}.found'] = str(sum(int(q[c]) for q in notext_q))
    tq = [q for q in Q if q not in notext_q]
    F[f'real.text.{k}.recall'] = f"{sum(int(q[c]) for q in tq) / len(tq):.3f}"
F['real.text.q'] = str(len(Q) - len(notext_q))
# extraction ceiling vs top-5
for path in ('fast', 'medium', 'heavy'):
    F[f'real.{path}.extracted'] = str(sum(int(p[f'answers_found_{path}']) for p in P))
F['real.heavy.top5'] = str(sum(int(q['found_heavy_everywhere']) for q in Q))
F['real.heavy.miss'] = str(len(Q) - int(F['real.heavy.top5']))
F['real.heavy.miss_extract'] = str(len(Q) - int(F['real.heavy.extracted']))
F['real.heavy.miss_retrieval'] = str(int(F['real.heavy.extracted']) - int(F['real.heavy.top5']))
F['real.fastonly'] = str(sum(1 for q in Q if q['found_fast_everywhere'] == '1' and q['found_heavy_everywhere'] == '0'))
F['real.heavyonly'] = str(sum(1 for q in Q if q['found_fast_everywhere'] == '0' and q['found_heavy_everywhere'] == '1'))
F['real.sql.returned'] = str(sum(1 for q in Q if q['heavy_sql_value'].strip()))
# parse F1 by text layer
def pf(path, has):
    v = [float(p[f'parse_f1_{path}']) for p in P if float(p['has_text']) == has and p[f'parse_f1_{path}'] != '']
    return f"{sum(v) / len(v):.3f}"
for path in ('fast', 'heavy'):
    F[f'real.pf1.text.{path}'] = pf(path, 1.0); F[f'real.pf1.notext.{path}'] = pf(path, 0.0)
nt = [p for p in P if float(p['has_text']) == 0]
F['real.route30.notext_heavy'] = str(sum(1 for p in nt if p['path@real@0.3'] == 'heavy'))
F['real.route30.text_heavy'] = str(sum(1 for p in P if float(p['has_text']) == 1 and p['path@real@0.3'] == 'heavy'))
F['real.heavy.sec_notext'] = f"{sum(float(p['sec_heavy']) for p in nt):.1f}"
# document-clustered paired bootstrap (2,000 resamples, seed 0)
def boot(a, b, n=2000, seed=0):
    by = collections.defaultdict(list)
    for q in Q: by[q['doc']].append(int(q[a]) - int(q[b]))
    docs = list(by); rng = random.Random(seed); ds = []
    for _ in range(n):
        s = []
        for _ in docs: s += by[rng.choice(docs)]
        ds.append(sum(s) / len(s))
    ds.sort(); d = sum(int(q[a]) - int(q[b]) for q in Q) / len(Q)
    return f"{100 * d:+.1f} [{100 * ds[int(.025 * n)]:+.1f}, {100 * ds[int(.975 * n) - 1]:+.1f}]"
F['real.ci.heavy_fast'] = boot('found_heavy_everywhere', 'found_fast_everywhere')
F['real.ci.page30_fast'] = boot('found_routed@0.3', 'found_fast_everywhere')
F['real.ci.page30_heavy'] = boot('found_routed@0.3', 'found_heavy_everywhere')
F['real.ci.medium_fast'] = boot('found_medium_everywhere', 'found_fast_everywhere')
# router quality on real pages (report.md table)
rep = (R / 'report.md').read_text()
m = re.search(r'\| real \|\s*\|\s*([\d.]+) \|\s*([\d.]+) \|\s*([\d.]+) \|', rep); F['real.router.sp_med'], F['real.router.auc_heavy'], F['real.router.sp_heavy'] = m.groups()
m = re.search(r'\| synthetic \|\s*\|\s*([-\d.]+) \|\s*([\d.]+) \|\s*([\d.]+) \|', rep); F['real.synrouter.sp_med'], F['real.synrouter.auc_heavy'], F['real.synrouter.sp_heavy'] = m.groups()
# first run before the two bug fixes
V1 = list(csv.DictReader(open(ROOT / 'results/real/real_v1/summary.csv')))
for r in V1:
    key = {('fast_everywhere', '-', ''): 'fast', ('heavy_everywhere', '-', ''): 'heavy', ('page_routed', 'real', '0.3'): 'page30', ('medium_everywhere', '-', ''): 'medium'}.get((r['setup'], r['router'], r['budget']))
    if key: F[f'realv1.{key}.recall'] = f"{float(r['recall']):.3f}"
cal = re.search(r'Calibration: (\d+) pages, (\d+) questions', rep); F['real.cal.pages'], F['real.cal.q'] = cal.groups()

# ---------- improvement steps 1-3 (copied from IMPROVEMENT_LOG.md, 2026-12-05) ----------
IMPROVE = {
    'imp.guard.pages_changed': '21', 'imp.guard.delta': '0 [0, 0]',
    'imp.text.d15': '+6.5 [0.0, +14.9]', 'imp.text.d30': '+0.7 [-2.1, +4.2]', 'imp.text.auc': '0.688', 'imp.text.auc_q': '0.691',
    'imp.text.q_on_docs': '9 questions on 3 documents',
    'imp.ret.base_hit5': '0.714', 'imp.ret.hd_hit5': '0.722', 'imp.ret.hd_hit5_d': '+0.7 [-1.0, +2.5]',
    'imp.ret.hd_hit10_d': '+1.8 [+0.4, +3.3]', 'imp.ret.hp_hit5_d': '+1.1 [-0.4, +2.6]', 'imp.ret.cap_hit5_d': '0 [0, 0]',
    'imp.ret.dt_hit5_d': '0 [-1.1, +1.1]', 'imp.ret.e2e30': '+0.0 [-2.7, +3.1]', 'imp.ret.q': '273',
    'imp.ret.syn_fast_before': '0.657', 'imp.ret.syn_fast_after': '0.680',
    'imp.synth_extractions': '256', 'imp.tests': '36 passed and 1 expected failure', 'imp.tests_total': '37',
    'heldout.real2': '60 documents, 535 pages, 259 questions', 'heldout.real3': '60 documents, 641 pages, 247 questions',
    # steps 3b-5, copied from IMPROVEMENT_LOG.md (ocr_eval.py prints parse F1 but writes no file; timings are from the log)
    'imp.ocr.pages': '68', 'imp.ocr.base': '0.533', 'imp.ocr.psm3': '0.624', 'imp.ocr.psm3_d': '+9.1 [+2.8, +12.6]',
    'imp.ocr.dpi_d': '-0.1 [-2.4, +2.6]', 'imp.ocr.deskew_d': '+0.3 [-0.5, +1.6]', 'imp.ocr.both_d': '-0.6 [-2.6, +1.8]',
    'imp.ocr.time_before': '108.7', 'imp.ocr.time_after': '133.8', 'imp.ocr.time_pct': '+23%',
    'imp.ocr.syn_before': '139', 'imp.ocr.syn_after': '135', 'imp.ocr.syn_of': '167', 'imp.ocr.syn_pages': '74',
    'imp.ocr.scan_q': '26', 'imp.ocr.psm6_has': '18', 'imp.ocr.psm3_has': '20',
    'imp.ocr.r2_d': '+5.1 [-1.2, +8.7]', 'imp.ocr.r3_d': '+7.4 [+0.5, +14.7]', 'imp.ocr.r2_pages': '76', 'imp.ocr.r3_pages': '82',
    'imp.emb.minilm_sec': '13.3', 'imp.emb.slow_min': '8', 'imp.emb.chunks': '600',
    'imp.sql.answered': '2', 'imp.sql.tokens': '400,000', 'imp.sql.model': 'qwen/qwen3.8-27b',
}
F.update(IMPROVE)

# ---------- held-out splits and ablations (recomputed from the per-question files) ----------
RR = ROOT / 'results/real'
def qload(tag): return list(csv.DictReader(open(RR / tag / 'questions.csv')))
def boot_pairs(pairs, n=2000, seed=0):
    by = collections.defaultdict(list)
    for d, a, b in pairs: by[d].append(b - a)
    docs = list(by); rng = random.Random(seed); ds = []
    for _ in range(n):
        s = []
        for _ in docs: s += by[rng.choice(docs)]
        ds.append(sum(s) / len(s))
    ds.sort(); d = sum(b - a for _, a, b in pairs) / len(pairs)
    return 100 * d, 100 * ds[int(.025 * n)], 100 * ds[int(.975 * n) - 1]
def ci_str(t): return "0 [0, 0]" if max(abs(x) for x in t) < 1e-9 else f"{t[0]:+.1f} [{t[1]:+.1f}, {t[2]:+.1f}]"
def sig(t): return t[1] > 0 or t[2] < 0
COLS = {'fast': 'found_fast_everywhere', 'medium': 'found_medium_everywhere', 'heavy': 'found_heavy_everywhere',
        'page15': 'found_routed@0.15', 'page30': 'found_routed@0.3', 'page50': 'found_routed@0.5'}
def cmp_runs(pairs_of_tags, col_a, col_b=None):
    """paired change col_b(B) - col_a(A); pairs_of_tags = [(tagA, tagB), ...]; documents of different splits stay distinct"""
    pairs = []
    for ta, tb in pairs_of_tags:
        A, B = qload(ta), qload(tb); assert [q['qid'] for q in A] == [q['qid'] for q in B]
        pairs += [(ta + '/' + a['doc'], int(a[col_a]), int(b[col_b or col_a])) for a, b in zip(A, B)]
    return boot_pairs(pairs)
HO = ('real2', 'real3')
hq = {t: qload(t) for t in HO}; hp = {t: list(csv.DictReader(open(RR / t / 'pages.csv'))) for t in HO}
hs = {t: list(csv.DictReader(open(RR / t / 'summary.csv'))) for t in HO}
def hrow(t, setup, router='-', budget=''):
    for r in hs[t]:
        if r['setup'] == setup and r['router'] == router and r['budget'] == budget: return r
    raise KeyError((t, setup, router, budget))
ho_rows = dict(real_rows, page50=('page_routed', 'real', '0.5'), doc50=('doc_routed', 'real', '0.5'), rand50=('random_pages', '-', '0.5'))
ho_rows.pop('synpage30')
for t in HO:
    rep_t = (RR / t / 'report.md').read_text()
    m = re.search(r'Calibration: (\d+) pages, (\d+) questions\. Test: (\d+) pages, (\d+) questions\. (\d+) test pages have no text layer', rep_t)
    F[f'ho.{t}.cal.pages'], F[f'ho.{t}.cal.q'], F[f'ho.{t}.test.pages'], F[f'ho.{t}.test.q'], F[f'ho.{t}.notext_pages'] = m.groups()
    assert int(F[f'ho.{t}.test.q']) == len(hq[t]) and int(F[f'ho.{t}.test.pages']) == len(hp[t])
    F[f'ho.{t}.test.docs'] = str(len({q['doc'] for q in hq[t]}))
    mct = json.load(open(ROOT / f'data/{t}_cal/manifest.json')); F[f'ho.{t}.cal.docs'] = str(len({p['doc'] for p in mct['pages']}))
    assert F[f'ho.{t}.cal.pages'] == str(len(mct['pages'])) and F[f'ho.{t}.cal.q'] == str(len(mct['qa']))
    m = re.search(r'\| real \|\s*\|\s*([\d.]+) \|\s*([\d.]+) \|\s*([\d.]+) \|', rep_t); F[f'ho.{t}.auc_heavy'] = m.group(2); F[f'ho.{t}.sp_heavy'] = m.group(3)
    for k, a in ho_rows.items():
        r = hrow(t, *a); F[f'ho.{t}.{k}.recall'] = f"{float(r['recall']):.3f}"; F[f'ho.{t}.{k}.sec'] = f"{float(r['sec']):.1f}"
nq = {t: len(hq[t]) for t in HO}; NQ = sum(nq.values())
F['ho.test.q'] = str(NQ); F['ho.test.docs'] = str(sum(int(F[f'ho.{t}.test.docs']) for t in HO))
F['ho.test.pages'] = str(sum(len(hp[t]) for t in HO)); F['ho.notext_pages'] = str(sum(int(F[f'ho.{t}.notext_pages']) for t in HO))
F['ho.cal.q'] = str(sum(int(F[f'ho.{t}.cal.q']) for t in HO)); F['ho.all.q'] = str(NQ + int(F['ho.cal.q']))
assert set(q['doc'] for q in hq['real2']).isdisjoint(q['doc'] for q in hq['real3'])
for k, a in ho_rows.items():   # pooled = question-weighted recall, summed time
    F[f'ho.pool.{k}.recall'] = f"{sum(float(hrow(t, *a)['recall']) * nq[t] for t in HO) / NQ:.3f}"
    F[f'ho.pool.{k}.sec'] = f"{sum(float(hrow(t, *a)['sec']) for t in HO):.1f}"
F['ho.pool.page30_below_heavy'] = f"{100 * (float(F['ho.pool.heavy.recall']) - float(F['ho.pool.page30.recall'])):.1f}"
F['ho.pool.page30.time_share'] = f"{100 * float(F['ho.pool.page30.sec']) / float(F['ho.pool.heavy.sec']):.0f}%"
F['ho.pool.page30_vs_rand'] = f"{100 * (float(F['ho.pool.page30.recall']) - float(F['ho.pool.rand30.recall'])):+.1f}"
F['ho.pool.docrule_vs_heavy'] = f"{100 * (float(F['ho.pool.docrule.recall']) - float(F['ho.pool.heavy.recall'])):+.1f}"
for name, a, b in (('heavy_fast', 'fast', 'heavy'), ('page30_heavy', 'heavy', 'page30'), ('page30_fast', 'fast', 'page30'),
                   ('page15_fast', 'fast', 'page15'), ('page50_heavy', 'heavy', 'page50'), ('medium_fast', 'fast', 'medium')):
    F[f'ho.ci.{name}'] = ci_str(cmp_runs([(t, t) for t in HO], COLS[a], COLS[b]))
# where heavy misses, scanned pages, SQL
ext = sum(int(p['answers_found_heavy']) for t in HO for p in hp[t]); top5 = sum(int(q[COLS['heavy']]) for t in HO for q in hq[t])
F['ho.heavy.miss'] = str(NQ - top5); F['ho.heavy.miss_extract'] = str(NQ - ext); F['ho.heavy.miss_retrieval'] = str(ext - top5)
ntq = []; nt_pages = 0; nt_heavy = 0; tx_heavy = 0
for t in HO:
    pgt = {(p['doc'], int(p['page'])): p for p in hp[t]}
    ntq += [q for q in hq[t] if float(pgt[(q['doc'], int(q['page']))]['has_text']) == 0]
    nt_heavy += sum(1 for p in hp[t] if float(p['has_text']) == 0 and p['path@real@0.3'] == 'heavy')
    tx_heavy += sum(1 for p in hp[t] if float(p['has_text']) == 1 and p['path@real@0.3'] == 'heavy')
F['ho.notext.q'] = str(len(ntq)); F['ho.route30.notext_heavy'] = str(nt_heavy); F['ho.route30.text_heavy'] = str(tx_heavy)
for k in ('fast', 'heavy', 'page30'): F[f'ho.notext.{k}.found'] = str(sum(int(q[COLS[k]]) for q in ntq))
F['ho.sql.returned'] = str(sum(1 for t in HO for q in hq[t] if q['heavy_sql_value'].strip()))
F['ho.fastonly'] = str(sum(1 for t in HO for q in hq[t] if q[COLS['fast']] == '1' and q[COLS['heavy']] == '0'))
F['ho.heavyonly'] = str(sum(1 for t in HO for q in hq[t] if q[COLS['fast']] == '0' and q[COLS['heavy']] == '1'))
# the real3 baseline was re-run with the default path: every found-flag must be identical
F['ho.rerun_identical'] = 'yes' if all(a == b for a, b in zip(qload('real3'), qload('real3_rerun'))) else 'NO'
assert F['ho.rerun_identical'] == 'yes'
# ablations: change of end-to-end recall (points), development split and held-out (per split and pooled)
ABL = {'guard': 'guard', 'text': 'textlabels', 'hd': 'headprefix+doctitle', 'cap': 'caption', 'psm3': 'ocrpsm3', 'emb': 'fe-minilm', 'sql': 'llmsql'}
for ak, suf in ABL.items():
    for sk in ('fast', 'heavy', 'page15', 'page30', 'page50'):
        if (RR / f'real_{suf}' / 'questions.csv').exists():
            t = cmp_runs([('real', f'real_{suf}')], COLS[sk]); F[f'abl.{ak}.dev.{sk}'] = ci_str(t); F[f'abl.{ak}.dev.{sk}.sig'] = 'yes' if sig(t) else 'no'
        if (RR / f'real2_{suf}' / 'questions.csv').exists():
            for t_ in HO:
                t = cmp_runs([(t_, f'{t_}_{suf}')], COLS[sk]); F[f'abl.{ak}.{t_}.{sk}'] = ci_str(t); F[f'abl.{ak}.{t_}.{sk}.sig'] = 'yes' if sig(t) else 'no'
            t = cmp_runs([(t_, f'{t_}_{suf}') for t_ in HO], COLS[sk]); F[f'abl.{ak}.pool.{sk}'] = ci_str(t); F[f'abl.{ak}.pool.{sk}.sig'] = 'yes' if sig(t) else 'no'
    if (RR / f'real2_{suf}' / 'summary.csv').exists():
        for sk, a in (('heavy', ('heavy_everywhere', '-', '')), ('page30', ('page_routed', 'real', '0.3'))):
            sb = sum(float(r['sec']) for t_ in HO for r in csv.DictReader(open(RR / f'{t_}_{suf}' / 'summary.csv')) if (r['setup'], r['router'], r['budget']) == a)
            F[f'abl.{ak}.pool.{sk}.sec'] = f"{sb:.1f}"
F['abl.psm3.pool.page30.time_pct'] = f"{100 * (float(F['abl.psm3.pool.page30.sec']) / float(F['ho.pool.page30.sec']) - 1):+.0f}%"
F['abl.n_sig_cells'] = str(sum(1 for k, v in F.items() if k.startswith('abl.') and '.pool.' in k and k.endswith('.sig') and v == 'yes'))
# retrieval hit@k with heavy extraction fixed (calibration + test questions; no router involved)
RT = ROOT / 'results/retrieval'
def hits(f, k):
    return {(r['split'], r['qid']): (r['doc'], 1 if r['first_rank'] not in ('', 'None', '-1') and 0 < int(float(r['first_rank'])) <= k else 0) for r in csv.DictReader(open(RT / f))}
def hit_cmp(pairs_of_files, k):
    pairs = []; ra = rb = n = 0
    for fa, fb in pairs_of_files:
        A, B = hits(fa, k), hits(fb, k); assert A.keys() == B.keys()
        pairs += [(fa + '/' + A[q][0], A[q][1], B[q][1]) for q in A]; ra += sum(v[1] for v in A.values()); rb += sum(v[1] for v in B.values()); n += len(A)
    return ra / n, rb / n, n, boot_pairs(pairs)
for k in (5, 10):
    for name, files in (('hd.r2', [('real2_base.csv', 'real2_hd.csv')]), ('hd.r3', [('real3_base.csv', 'real3_hd.csv')]),
                        ('hd.pool', [('real2_base.csv', 'real2_hd.csv'), ('real3_base.csv', 'real3_hd.csv')]),
                        ('emb.minilm', [('base.csv', 'fe_minilm.csv')]), ('emb.bge', [('base.csv', 'fe_bge.csv')]), ('emb.e5', [('base.csv', 'fe_e5.csv')])):
        a, b, n, t = hit_cmp(files, k)
        F[f'ret.{name}.hit{k}.before'] = f"{a:.3f}"; F[f'ret.{name}.hit{k}.after'] = f"{b:.3f}"; F[f'ret.{name}.n'] = str(n)
        F[f'ret.{name}.hit{k}'] = ci_str(t); F[f'ret.{name}.hit{k}.sig'] = 'yes' if sig(t) else 'no'; F[f'ret.{name}.hit{k}.d'] = f"{t[0]:+.1f}"
assert F['ret.hd.pool.n'] == F['ho.all.q']
# development retrieval cells (4 variants x hit@1/3/5/10) recomputed with the same bootstrap; the log's values came from another RNG
nsig_dev = 0
for name, fb in (('hp', 'headprefix.csv'), ('dt', 'doctitle.csv'), ('hd', 'head_doc.csv'), ('cap', 'caption.csv')):
    for k in (1, 3, 5, 10):
        a, b, n, t = hit_cmp([('base.csv', fb)], k); F[f'ret.{name}.dev.hit{k}'] = ci_str(t); nsig_dev += sig(t)
F['ret.dev.n_sig_cells'] = str(nsig_dev); assert nsig_dev == 1, nsig_dev   # the text says 'one of sixteen'
F.update({'imp.ret.hp_hit5_d': F['ret.hp.dev.hit5'], 'imp.ret.dt_hit5_d': F['ret.dt.dev.hit5'], 'imp.ret.hd_hit5_d': F['ret.hd.dev.hit5'],
          'imp.ret.hd_hit10_d': F['ret.hd.dev.hit10'], 'imp.ret.cap_hit5_d': F['ret.cap.dev.hit5'],
          'imp.text.d15': F['abl.text.dev.page15'], 'imp.text.d30': F['abl.text.dev.page30'], 'imp.guard.delta': F['abl.guard.dev.page30'], 'imp.ret.e2e30': F['abl.hd.dev.page30']})
# significant pooled held-out cells for the prefixes: end-to-end recall cells plus retrieval hit@k cells
F['abl.n_sig_cells'] = str(sum(1 for k, v in F.items() if k.startswith('abl.') and '.pool.' in k and k.endswith('.sig') and v == 'yes')
                           + sum(1 for k in ('ret.hd.pool.hit5.sig', 'ret.hd.pool.hit10.sig') if F[k] == 'yes'))
F['ho.ci.page50_fast'] = ci_str(cmp_runs([(t, t) for t in HO], COLS['fast'], COLS['page50']))
F['real.ci.page30_medium'] = ci_str(cmp_runs([('real', 'real')], COLS['medium'], COLS['page30']))
F.update({'imp.emb.bge_sec': '99.7', 'imp.emb.e5_sec': '87.6'})   # IMPROVEMENT_LOG.md, 600 chunks embedded alone
F['heldout.status'] = 'DONE'
mc = json.load(open(ROOT / 'data/real_cal/manifest.json')); F['real.cal.docs'] = str(len({p['doc'] for p in mc['pages']}))
assert F['real.cal.pages'] == str(len(mc['pages'])) and F['real.cal.q'] == str(len(mc['qa']))
# demo screenshots (scripts/demo.py --doc doc2_037.pdf --budget 0.6 and rag_ingest.py on demo_docs, run 2026-12-05 in a copy of the repo)
F.update({'demo.routed_sec': '4.99', 'demo.heavy_sec': '12.35', 'demo.pages': '9', 'demo.heavy_pages': '3', 'demo.scan_pages': '7',
          'demo.ingest_pages': '24', 'demo.ingest_mix': '16 heavy, 7 fast and 1 medium', 'demo.sql': '9676.2'})
# derived values used in the text
F['real.notext.heavy.pct'] = f"{100 * int(F['real.notext.heavy.found']) / int(F['real.notext.q']):.0f}%"
F['llm.page_learned@30.time_share'] = f"{100 * float(F['llm.page_learned@30.sec']) / float(F['llm.uniform_heavy.sec']):.0f}%"
json.dump(F, open(OUT, 'w'), indent=1, sort_keys=True)
print(len(F), 'facts ->', OUT)
