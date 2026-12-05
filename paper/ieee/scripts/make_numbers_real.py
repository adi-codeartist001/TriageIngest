"""Write paper/ieee/numbers_real.tex: the numbers added to the IEEE paper on 2026-12-05 (LLM answers, extraction quality,
MiniLM, real OHR-Bench documents, improvement steps). They are read from report/build/facts.json, the same file the
B.Tech report uses, so the paper and the report cannot disagree. Build that file first:
    python3 report/build/build_facts.py . report/build/facts.json
usage (repo root): python3 paper/ieee/scripts/make_numbers_real.py"""
import json, pathlib

F = json.load(open('report/build/facts.json'))
M = {  # tex key -> facts.json key
    'rTestQ': 'real.test.q', 'rTestDocs': 'real.test.docs', 'rTestPages': 'real.test.pages', 'rNoText': 'real.test.notext_pages',
    'rCalDocs': 'real.cal.docs', 'rCalPages': 'real.cal.pages', 'rCalQ': 'real.cal.q', 'rDomains': 'real.domains',
    'rNoTextQ': 'real.notext.q', 'rNoTextQPages': 'real.notext.q_pages', 'rNoTextHeavyFound': 'real.notext.heavy.found', 'rTextQ': 'real.text.q',
    'rTextFast': 'real.text.fast.recall', 'rTextHeavy': 'real.text.heavy.recall', 'rTextPage': 'real.text.page30.recall',
    'rRouteNoText': 'real.route30.notext_heavy', 'rRouteText': 'real.route30.text_heavy', 'rHeavySecNoText': 'real.heavy.sec_notext',
    'rHeavyMiss': 'real.heavy.miss', 'rMissExtract': 'real.heavy.miss_extract', 'rMissRetrieval': 'real.heavy.miss_retrieval',
    'rHeavyExtracted': 'real.heavy.extracted', 'rFastExtracted': 'real.fast.extracted', 'rSqlReturned': 'real.sql.returned',
    'rFastOnly': 'real.fastonly', 'rHeavyOnly': 'real.heavyonly',
    'rAucHeavy': 'real.router.auc_heavy', 'rSpHeavy': 'real.router.sp_heavy', 'rSynAucHeavy': 'real.synrouter.auc_heavy', 'rSynSpHeavy': 'real.synrouter.sp_heavy',
    'rPfTextFast': 'real.pf1.text.fast', 'rPfTextHeavy': 'real.pf1.text.heavy', 'rPfNoTextFast': 'real.pf1.notext.fast', 'rPfNoTextHeavy': 'real.pf1.notext.heavy',
    'rCiHeavyFast': 'real.ci.heavy_fast', 'rCiPageHeavy': 'real.ci.page30_heavy', 'rCiPageFast': 'real.ci.page30_fast', 'rCiMediumFast': 'real.ci.medium_fast',
    'rVoneFast': 'realv1.fast.recall', 'rVoneHeavy': 'realv1.heavy.recall', 'rVonePage': 'realv1.page30.recall', 'rVoneMedium': 'realv1.medium.recall',
    'impGuardPages': 'imp.guard.pages_changed', 'impGuardD': 'imp.guard.delta', 'impTextD15': 'imp.text.d15', 'impTextD30': 'imp.text.d30',
    'impTextAuc': 'imp.text.auc', 'impTextAucQ': 'imp.text.auc_q', 'impTextQ': 'imp.text.q_on_docs',
    'impRetQ': 'imp.ret.q', 'impRetBase': 'imp.ret.base_hit5', 'impRetHd': 'imp.ret.hd_hit5', 'impRetHdD': 'imp.ret.hd_hit5_d', 'impRetHdTenD': 'imp.ret.hd_hit10_d',
    'impRetHpD': 'imp.ret.hp_hit5_d', 'impRetDtD': 'imp.ret.dt_hit5_d', 'impRetCapD': 'imp.ret.cap_hit5_d', 'impRetEtoE': 'imp.ret.e2e30',
    'impSynBefore': 'imp.ret.syn_fast_before', 'impSynAfter': 'imp.ret.syn_fast_after', 'impSynthExtr': 'imp.synth_extractions', 'impTests': 'imp.tests',
    'heldTwo': 'heldout.real2', 'heldThree': 'heldout.real3',
    'llmModel': 'llm.model', 'llmN': 'llm.uniform_heavy.n',
    'embProdR': 'emb.prod.recall5', 'embProdM': 'emb.prod.mrr10', 'embMiniR': 'emb.prod_minilm.recall5', 'embMiniM': 'emb.prod_minilm.mrr10',
    'embMiniAloneR': 'emb.minilm.recall5', 'embMiniAloneM': 'emb.minilm.mrr10',
}
for name, key in (('Fast', 'fast'), ('Medium', 'medium'), ('Heavy', 'heavy'), ('DocRule', 'docrule'), ('PageFifteen', 'page15'), ('PageThirty', 'page30'),
                  ('DocFifteen', 'doc15'), ('DocThirty', 'doc30'), ('RandFifteen', 'rand15'), ('RandThirty', 'rand30'), ('OracleThirty', 'oracle30'), ('SynThirty', 'synpage30')):
    M[f'r{name}'] = f'real.{key}.recall'; M[f'r{name}Sec'] = f'real.{key}.sec'; M[f'r{name}Hv'] = f'real.{key}.heavy_pct'
for name, key in (('Fast', 'uniform_fast'), ('Fifteen', 'page_learned@15'), ('Thirty', 'page_learned@30'), ('Heavy', 'uniform_heavy')):
    for m in ('em', 'evidence_retrieved', 'abstain', 'hallucinated', 'sec', 'reader_acc_given_evidence'):
        M[f'llm{name}' + {'em': 'Em', 'evidence_retrieved': 'Ev', 'abstain': 'Abst', 'hallucinated': 'Hall', 'sec': 'Sec', 'reader_acc_given_evidence': 'Reader'}[m]] = f'llm.{key}.{m}'
M['llmThirtyShare'] = 'llm.page_learned@30.time_share'
for name, key in (('ScanTextNormal', 'scan_text_normal'), ('ScanTextPoor', 'scan_text_poor'), ('ScanTabNormal', 'scan_table_normal'), ('ScanTabPoor', 'scan_table_poor'),
                  ('Table', 'table'), ('Csv', 'csv'), ('Chart', 'chart'), ('All', 'ALL')):
    M[f'q{name}Pages'] = f'eq.{key}.pages'
    for path in ('fast', 'medium', 'heavy'):
        for m in ('cer', 'teds', 'parse_f1'):
            k = f'eq.{key}.{path}.{m}'
            if k in F: M[f'q{name}{path.capitalize()}' + {'cer': 'Cer', 'teds': 'Teds', 'parse_f1': 'Pf'}[m]] = k

# held-out splits real2 + real3 and the improvement switches (added 2026-12-05 after step 7)
M.update({'hoTestQ': 'ho.test.q', 'hoTestDocs': 'ho.test.docs', 'hoTestPages': 'ho.test.pages', 'hoNoText': 'ho.notext_pages', 'hoCalQ': 'ho.cal.q', 'hoAllQ': 'ho.all.q',
          'hoTwoTestQ': 'ho.real2.test.q', 'hoThreeTestQ': 'ho.real3.test.q',
          'hoCiPageHeavy': 'ho.ci.page30_heavy', 'hoCiHeavyFast': 'ho.ci.heavy_fast', 'hoPageShare': 'ho.pool.page30.time_share', 'hoPageVsRand': 'ho.pool.page30_vs_rand',
          'hoDocRuleVsHeavy': 'ho.pool.docrule_vs_heavy', 'hoAucTwo': 'ho.real2.auc_heavy', 'hoAucThree': 'ho.real3.auc_heavy', 'hoRouteNoText': 'ho.route30.notext_heavy',
          'hoMiss': 'ho.heavy.miss', 'hoMissRetrieval': 'ho.heavy.miss_retrieval', 'hoFastOnly': 'ho.fastonly', 'hoSqlReturned': 'ho.sql.returned',
          'ablTextDevFifteen': 'abl.text.dev.page15', 'ablTextDevThirty': 'abl.text.dev.page30', 'ablTextPoolFifteen': 'abl.text.pool.page15', 'ablTextPoolThirty': 'abl.text.pool.page30',
          'ablGuardDev': 'abl.guard.dev.page30', 'ablGuardPool': 'abl.guard.pool.page30', 'ablCapPool': 'abl.cap.pool.page30',
          'ablHdDevHeavy': 'abl.hd.dev.heavy', 'ablHdDevThirty': 'abl.hd.dev.page30', 'ablHdPoolHeavy': 'abl.hd.pool.heavy', 'ablHdPoolThirty': 'abl.hd.pool.page30',
          'ablPsmDevHeavy': 'abl.psm3.dev.heavy', 'ablPsmDevThirty': 'abl.psm3.dev.page30', 'ablPsmPoolHeavy': 'abl.psm3.pool.heavy', 'ablPsmPoolThirty': 'abl.psm3.pool.page30',
          'ablPsmTimePct': 'abl.psm3.pool.page30.time_pct', 'ablEmbDevThirty': 'abl.emb.dev.page30', 'ablSqlDev': 'abl.sql.dev.heavy', 'ablNSig': 'abl.n_sig_cells',
          'retHdPoolFive': 'ret.hd.pool.hit5', 'retHdPoolTen': 'ret.hd.pool.hit10', 'retHdPoolFiveBefore': 'ret.hd.pool.hit5.before', 'retHdPoolTenBefore': 'ret.hd.pool.hit10.before',
          'retMiniFive': 'ret.emb.minilm.hit5', 'retBgeFive': 'ret.emb.bge.hit5', 'retEfiveFive': 'ret.emb.e5.hit5', 'retBgeFiveD': 'ret.emb.bge.hit5.d', 'retEfiveFiveD': 'ret.emb.e5.hit5.d',
          'ocrPages': 'imp.ocr.pages', 'ocrBase': 'imp.ocr.base', 'ocrPsm': 'imp.ocr.psm3', 'ocrPsmD': 'imp.ocr.psm3_d', 'ocrDpiD': 'imp.ocr.dpi_d', 'ocrDeskewD': 'imp.ocr.deskew_d',
          'ocrTimePct': 'imp.ocr.time_pct', 'ocrSynBefore': 'imp.ocr.syn_before', 'ocrSynAfter': 'imp.ocr.syn_after', 'ocrSynOf': 'imp.ocr.syn_of', 'ocrScanQ': 'imp.ocr.scan_q',
          'ocrPsmSixHas': 'imp.ocr.psm6_has', 'ocrPsmThreeHas': 'imp.ocr.psm3_has', 'ocrRTwoD': 'imp.ocr.r2_d', 'ocrRThreeD': 'imp.ocr.r3_d',
          'embSlowMin': 'imp.emb.slow_min', 'embBgeSec': 'imp.emb.bge_sec', 'embEfiveSec': 'imp.emb.e5_sec', 'embMiniSec': 'imp.emb.minilm_sec', 'rCiPageMedium': 'real.ci.page30_medium', 'hoCiPageFiftyFast': 'ho.ci.page50_fast', 'sqlAnswered': 'imp.sql.answered', 'impTestsTotal': 'imp.tests_total'})
for name, key in (('Fast', 'fast'), ('Heavy', 'heavy'), ('DocRule', 'docrule'), ('PageFifteen', 'page15'), ('PageThirty', 'page30'), ('PageFifty', 'page50'),
                  ('DocThirty', 'doc30'), ('RandThirty', 'rand30'), ('OracleThirty', 'oracle30')):
    for tag, t in (('Two', 'real2'), ('Three', 'real3'), ('Pool', 'pool')):
        M[f'ho{tag}{name}'] = f'ho.{t}.{key}.recall'; M[f'ho{tag}{name}Sec'] = f'ho.{t}.{key}.sec'

lines = ['% generated by paper/ieee/scripts/make_numbers_real.py from report/build/facts.json -- do not edit by hand', '\\makeatletter']
for k, fk in sorted(M.items()):
    v = F[fk].replace('%', '\\%').replace('_', '\\_')
    lines.append(f'\\expandafter\\def\\csname tv@{k}\\endcsname{{{v}}}')
lines.append('\\makeatother')
pathlib.Path('paper/ieee/numbers_real.tex').write_text('\n'.join(lines) + '\n')
print(len(M), 'numbers -> paper/ieee/numbers_real.tex')
