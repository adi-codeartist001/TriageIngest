"""Write paper/acl/numbers.tex: every number quoted in the ACL paper, computed from paper/facts.json, paper/results/ and
paper/acl/results/. The .tex uses them as \\V{key}; an unknown key stops compilation, so nothing is typed by hand.
usage (repo root): python paper/acl/scripts/make_numbers.py"""
import json, pathlib, pandas as pd

P = pathlib.Path("paper"); A = P / "acl" / "results"; f = json.load(open(P / "facts.json")); R = P / "results"
V = {}


def put(k, v):
    assert k not in V, k; V[k] = v


pct = lambda x, d=1: f"{100 * x:.{d}f}\\%"
pts = lambda x, d=1: f"{x:+.{d}f}".replace("-", "$-$")
r3 = lambda x: f"{x:.3f}"
sec1 = lambda x: f"{x:.1f}"
ci_ = lambda c: f"{pts(c[0])} [{pts(c[1])}, {pts(c[2])}]"
intc = lambda x: f"{int(x):,}".replace(",", "{,}")

# ---------------- data
put("nTestPages", intc(f["n_test_pages"])); put("nTestQ", intc(f["n_test_q"])); put("nTestDocs", intc(f["n_test_docs"]))
for s in ("test", "test3", "test4", "test5"): put(f"pages{s}", intc(f["split_pages"][s])); put(f"q{s}", intc(f["split_q"][s]))
cal = json.load(open("data/cal/manifest.json")); put("calPages", intc(len(cal["pages"]))); put("calQ", intc(len(cal["qa"])))
put("calDocs", intc(len({p["doc"] for p in cal["pages"] if p["doc"].endswith(".pdf")})))
put("calCsv", intc(sum(p["kind"] == "csv" for p in cal["pages"])))
for k, v in f["page_kinds"].items(): put(f"kind{k.replace('_', '')}", intc(v))
put("scanChartShare", pct(f["scan_chart_share"]))
KT = pd.read_csv(R / "kind_truth_4splits.csv", index_col=0)
put("scanChartHeavyTimeShare", pct(KT.loc[["scan_text", "scan_table", "chart"], "heavy_sec"].sum() / KT.heavy_sec.sum()))
put("profMs", f"{f['prof_ms_per_page']:.1f}"); put("profShare", pct(f["prof_share_of_heavy"]))
put("aggN", intc(f["agg_n"]))

# ---------------- uniform and rule pipelines
for k in ("fast", "medium", "heavy", "docrule", "cascade"):
    put(f"{k}Recall", r3(f[f"{k}_recall"])); put(f"{k}Sd", r3(f[f"{k}_sd"])); put(f"{k}Sec", sec1(f[f"{k}_sec"]))
    put(f"{k}CostPct", pct(f[f"{k}_sec"] / f["heavy_sec"]))
put("fastMiss", pct(1 - f["fast_recall"])); put("docruleHeavyShare", pct(f["docrule_heavy_share"])); put("cascadeSaving", pct(f["cascade_saving"]))
S = pd.read_csv(R / "summary.csv"); cm = S[S.config == "cascade_med"].iloc[0]
put("cascadeHeavyShare", pct(cm.frac_heavy)); put("cascadeMedShare", pct(cm.frac_medium))

# ---------------- per page type
for k in ("text", "table", "mixed", "scan_text", "scan_table", "chart", "csv"):
    kk = k.replace("_", "")
    for p in ("fast", "medium", "heavy"): put(f"surv{kk}{p}", pct(f[f"kind_{k}"][p]))
    ms = f[f"kind_{k}"]["heavy_ms"]; put(f"heavyMs{kk}", f"{ms / 1000:.1f}~s" if ms >= 500 else (f"{ms:.0f}~ms" if ms >= 10 else f"{ms:.1f}~ms"))

def ms1(v): return (f"{v:,.0f}" if v >= 100 else f"{v:,.1f}").replace(",", "{,}")
for k, kk in (("text", "Text"), ("table", "Table"), ("scan_text", "Scantext"), ("scan_table", "Scantable"), ("chart", "Chart")):
    for p, pp in (("fast", "fast"), ("medium", "med"), ("heavy", "hv")): put(f"{pp}Ms{kk}", ms1(f[f"kind_{k}"][f"{p}_ms"]))

# ---------------- learned routing
for b in (3, 15, 30, 45, 70, 100):
    put(f"rf{b}Recall", r3(f[f"page_rf_{b}_recall"])); put(f"rf{b}Sec", sec1(f[f"page_rf_{b}_sec"])); put(f"rf{b}CostPct", pct(f[f"page_rf_{b}_costfrac"]))
    put(f"rf{b}HeavyShare", pct(f[f"mix_{b}"][2]))
    for m in ("doc_rf", "page_random", "page_oracle"): put(f"{m.replace('_', '')}{b}Recall", r3(f[f"{m}_{b}_recall"]))
Ssum = pd.read_csv(R / "summary.csv")
for b in (15, 30, 45, 70, 100): put(f"rf{b}Sd", r3(Ssum[(Ssum.config == "page_rf") & (Ssum.budget_frac.round(2) == b / 100)].recall_std.iloc[0]))
put("rf30OverFastPts", f"{100 * (f['page_rf_30_recall'] - f['fast_recall']):.1f}")
allb = sorted(int(k.split("_")[-1]) for k in f if k.startswith("ci_page_random_"))
put("randAllMin", f"{min(f[f'ci_page_random_{b}'][0] for b in allb):.1f}"); put("randAllMax", f"{max(f[f'ci_page_random_{b}'][0] for b in allb):.1f}")
put("randAllSig", "yes" if all(f[f"ci_page_random_{b}"][1] > 0 for b in allb) else "no")
c3 = f["ci_doc_rf_3"]; put("ciDocThree", f"{pts(c3[0], 2)} [{pts(c3[1], 2)}, {pts(c3[2], 2)}]"); put("docSigBudgets", ", ".join(f"{b}\\%" for b in allb if f[f"ci_doc_rf_{b}"][1] > 0 or f[f"ci_doc_rf_{b}"][2] < 0))
put("rf30OfHeavy", pct(f["page_rf_30_recall"] / f["heavy_recall"])); put("rf30OverFast", pct(f["page_rf_30_recall"] / f["fast_recall"] - 1))
put("rf70OfHeavy", pct(f["page_rf_70_recall"] / f["heavy_recall"]))
for b in (15, 30, 45, 70):   # facts.json stores the bootstrap CIs in points already
    for m, key in (("doc_rf", "Doc"), ("page_random", "Rand"), ("page_oracle", "Oracle")):
        c = list(f[f"ci_{m}_{b}"]); put(f"ci{key}{b}", ci_(c)); put(f"d{key}{b}", pts(c[0]))
        put(f"sig{key}{b}", "$^{*}$" if (c[1] > 0 or c[2] < 0) else "")
for t in (75, 80, 85, 90):
    for m, key in (("page_rf", "Rf"), ("doc_rf", "Doc"), ("page_random", "Rand"), ("page_oracle", "Oracle")): put(f"tgt{key}{t}", pct(f[f"target_{m}_{t}"]))
eqd = [100 * (f[f"eq_page_rf_{c}"] - f[f"eq_doc_rf_{c}"]) for c in (10, 20, 30, 40, 50, 60, 70, 80)]
put("eqDocMin", f"{min(eqd):.1f}"); put("eqDocMax", f"{max(eqd):.1f}")
rdmin = min(f[f"ci_page_random_{b}"][0] for b in (15, 30, 45, 70)); rdmax = max(f[f"ci_page_random_{b}"][0] for b in (15, 30, 45, 70))
put("randMin", f"{rdmin:.1f}"); put("randMax", f"{rdmax:.1f}")
ddmin = min(f[f"ci_doc_rf_{b}"][0] for b in (15, 30, 45, 70)); ddmax = max(f[f"ci_doc_rf_{b}"][0] for b in (15, 30, 45, 70))
put("docMin", f"{ddmin:.1f}"); put("docMax", f"{ddmax:.1f}")
odmin = min(-f[f"ci_page_oracle_{b}"][0] for b in (15, 30, 45, 70)); odmax = max(-f[f"ci_page_oracle_{b}"][0] for b in (15, 30, 45, 70))
put("oracleMin", f"{odmin:.1f}"); put("oracleMax", f"{odmax:.1f}")

# ---------------- router families
for m in ("rf", "gbt", "ridge"):
    for p in ("medium", "heavy"):
        d = f[f"diag_{m}_{p}"]; put(f"auc{m}{p}", r3(d["auc"])); put(f"sp{m}{p}", r3(d["spearman"])); put(f"fur{m}{p}", pct(d["fur"]))
    put(f"over{m}", pct(f["over_budget_share"][f"page_{m}"])); put(f"eq40{m}", r3(f[f"eq_page_{m}_40"])); put(f"eq80{m}", r3(f[f"eq_page_{m}_80"]))
put("nBudgetRuns", intc(f["n_budget_runs"]))
rb = sorted(int(k.split("_")[-1]) for k in f if k.startswith("ci_page_ridge_"))
rd = {b: -f[f"ci_page_ridge_{b}"][0] for b in rb}; put("ridgeNomMin", f"{min(rd.values()):.1f}"); put("ridgeNomMax", f"{max(rd.values()):.1f}")
sig = [b for b in rb if f[f"ci_page_ridge_{b}"][2] < 0]; put("ridgeSigFrom", f"{min(sig)}\\%"); put("ridgeSigAll", "yes" if sig == [b for b in rb if b >= min(sig)] else "no")
ex = [f[f"page_ridge_{b}_sec"] / f[f"page_rf_{b}_sec"] - 1 for b in (15, 30, 45, 70)]; put("ridgeExtraMin", f"{100 * min(ex):.0f}"); put("ridgeExtraMax", f"{100 * max(ex):.0f}")
ctt = pd.read_csv(R / "cost_to_target.csv")
for m, key in (("page_rf", "Rf"), ("doc_rf", "Doc"), ("page_random", "Rand"), ("page_oracle", "Oracle")):
    for t in (75, 80, 85, 90): put(f"tgtCnt{key}{t}", str(int(ctt[(ctt.config == m) & (ctt.target.round(2) == t / 100)]["count"].iloc[0])))
eqm = max(abs(f[f"eq_page_{a}_{c}"] - f[f"eq_page_{b}_{c}"]) for c in (10, 20, 30, 40, 50, 60, 70, 80) for a in ("rf", "gbt", "ridge") for b in ("rf", "gbt", "ridge"))
put("eqFamilyMaxDiff", f"{100 * eqm:.1f}")
fi = pd.read_csv(R / "feature_importance.csv").set_index("feature").importance
for k in ("n_lines", "n_words", "num_line_frac"): put(f"imp{k.replace('_', '')}", f"{fi[k]:.3f}")

# ---------------- off-the-shelf parser and SQL
put("pfRecall", r3(f["p4_recall"])); put("pfSec", f"{f['p4_sec']:.0f}"); put("pfTest", r3(f["p4_split"]["test"][0])); put("pfTestThree", r3(f["p4_split"]["test3"][0]))
put("oursTwoRecall", r3(f["ours_heavy_2split_recall"])); put("oursTwoSec", f"{f['ours_heavy_2split_sec']:.0f}")
put("oursVsPfPts", f"{100 * (f['ours_heavy_2split_recall'] - f['p4_recall']):.1f}"); put("oursVsPfCost", pct(1 - f["ours_heavy_2split_sec"] / f["p4_sec"]))
put("routerAtPfSec", f"{f['router_at_p4_recall_sec']:.0f}"); put("routerAtPfSave", pct(1 - f["router_at_p4_recall_sec"] / f["p4_sec"]))
import pickle, collections
nk = collections.Counter(); p4 = {s_: json.load(open(R / "p4llm" / f"{s_}.json")) for s_ in ("test", "test3")}; pooled = collections.Counter()
for s_ in ("test", "test3"):
    qk = pickle.load(open(R / "hits" / f"{s_}.pkl", "rb"))["_meta"]["qkind"]; c_ = collections.Counter(qk.values())
    for k, n in c_.items(): nk[k] += n; pooled[k] += p4[s_][f"recall_{k}"] * n
for k in ("table", "mixed", "csv", "scan_table", "scan_text"):
    put(f"pf{k.replace('_', '')}", pct(pooled[k] / nk[k])); put(f"ourstwo{k.replace('_', '')}", pct(f[f"ours_kind2_{k}"]))
put("aggSql", pct(f["agg_sql"], 0)); put("aggRag", pct(f["agg_rag"]))
for k in ("sum", "argmax", "count"): put(f"agg{k}Rag", pct(f["agg"][k]["rag"]))
ab = pd.read_csv(R / "ablation.csv"); ab = ab[ab.split == "test"].set_index("variant")
put("abRecall", r3(ab.loc["bm25+tfidf+graph", "recall5"])); put("abGraphMrr", r3(ab.loc["graph (PPR)", "mrr10"]))
put("abOursMrr", r3(ab.loc["bm25+tfidf+graph", "mrr10"])); put("abOursNdcg", r3(ab.loc["bm25+tfidf+graph", "ndcg10"]))
put("abLsaRecall", r3(ab.loc["dense (LSA)", "recall5"])); put("abBmMrr", r3(ab.loc["bm25", "mrr10"]))
for v, k in (("bm25", "Bm"), ("tfidf", "Tf"), ("dense (LSA)", "Lsa"), ("graph (PPR)", "Gr"), ("bm25+tfidf", "BmTf"), ("bm25+tfidf+graph", "Ours"),
             ("bm25+tfidf+dense", "BmTfLsa"), ("dense+graph", "LsaGr"), ("all four", "All")):
    for c, cc in (("recall5", "R"), ("mrr10", "M"), ("ndcg10", "N")): put(f"ab{k}{cc}", r3(ab.loc[v, c]))

# ---------------- new analyses (paper/acl/results)
c = json.load(open(A / "case.json")); t = c["totals"]
put("caseDoc", c["doc"].replace("_", "\\_")); put("casePages", str(c["n_pages"])); put("caseKinds", str(len(c["kinds"])))
put("caseQ", str(t["n_q"])); put("caseFast", str(t["fast_found"])); put("caseRouted", str(t["routed_found"])); put("caseHeavy", str(t["heavy_found"]))
put("caseRoutedSec", f"{t['routed_ms'] / 1000:.2f}"); put("caseHeavySec", f"{t['heavy_ms'] / 1000:.2f}")
put("caseNHeavy", str(sum(p["path"] == "heavy" for p in c["pages"])))
ru = json.load(open(A / "rules.json"))
for k, key in (("rules_removed", "On"), ("rules_kept", "Off")):
    put(f"rule{key}Ev", pct(ru[k]["evidence"])); put(f"rule{key}Tab", pct(ru[k]["table_recovered"])); put(f"rule{key}Sql", pct(ru[k]["sql_answers"]))
put("rulePages", str(ru["rules_removed"]["n_pages"])); put("ruleQ", str(ru["rules_removed"]["n_q"]))
er = json.load(open(A / "errors.json")); ec = er["categories"]
put("errQ", str(er["n_q"])); put("errFound", str(ec["found"])); put("errMiss", str(er["n_q"] - ec["found"]))
for k in ("no_table_recovered", "entity_misread", "value_misread", "row_lost"): put(f"err{k.replace('_', '')}", str(ec.get(k, 0)))
sq = json.load(open(A / "scan_quality.json"))
for k, v in sq.items(): put(k, v)
sh = json.load(open(A / "shortcut.json"))
put("shortPoor", str(sh["n_poor"])); put("shortScans", str(sh["n_scans"]))
for b in (0.15, 0.3, 0.45, 0.7):
    r = sh[f"beta_{b}"]; bb = int(round(100 * b))
    put(f"short{bb}Drop", f"{100 * (r['as_trained']['recall'] - r['artifact_hidden']['recall']):.1f}"); put(f"short{bb}PoorUp", str(r["artifact_hidden"]["poor_upgraded"]))
put("shortGainPoor", f"{sh['beta_0.3']['as_trained']['pred_heavy_gain_poor']:.2f}"); put("shortGainNormal", f"{sh['beta_0.3']['artifact_hidden']['pred_heavy_gain_poor']:.2f}")
fl = json.load(open(A / "floor.json"))
for b in (0.15, 0.3, 0.7):
    bb = int(round(100 * b)); a0, a1 = fl[f"beta_{b}_floor_0.0"], fl[f"beta_{b}_floor_0.1"]
    put(f"floor{bb}WasteOff", str(a0["upgraded_without_gain"])); put(f"floor{bb}WasteOn", str(a1["upgraded_without_gain"]))
    put(f"floor{bb}UpOff", str(a0["upgraded"])); put(f"floor{bb}UpOn", str(a1["upgraded"])); put(f"floor{bb}Drop", f"{100 * (a0['recall'] - a1['recall']):.1f}")
ck = json.load(open(A / "chunks_chunkonly.json"))
for per in ("1", "4", "8", "16"): put(f"chunkMrr{per}", r3(ck[per]["heavy"]["mrr_all"])); put(f"chunkRecall{per}", r3(ck[per]["heavy"]["chunk_all"]))
put("sqlAloneTable", pct(ck["8"]["heavy"]["sql_table"])); put("chunkTable", pct(ck["8"]["heavy"]["chunk_table"]))

sa = json.load(open(A / "saturation.json"))
put("satHeavy", str(sa["heavy_found"])); put("satRouted", str(sa["routed_found"])); put("satLost", str(sa["lost"])); put("satFloor", str(sa["lost_below_floor"]))
put("satPoor", str(sa["lost_poor_scans"])); put("satGainMin", f"{sa['floor_gain_min']:.2f}"); put("satGainMax", f"{sa['floor_gain_max']:.2f}"); assert sa["other"] == 0

# ---------------- earlier software stack (team's report, reports/REPORT_CH5_CH6.md)
import re
rep = open("reports/REPORT_CH5_CH6.md").read()
m_ = re.search(r"\| Heavy everywhere \| (0\.\d+) \| ([\d.]+) \|", rep); put("oldHeavyRecall", m_.group(1)); put("oldHeavySec", m_.group(2))
m_ = re.search(r"over doc-level \*\*(\+[\d.]+) pts .*?at 15 %\*\*, (\+[\d.]+) \(.*?at 30 %, (\+[\d.]+) \(.*?at 45 %, (\+[\d.]+) \(.*?at 70 %", rep)
for b, g in zip((15, 30, 45, 70), m_.groups()): put(f"oldDoc{b}", g)
m_ = re.search(r"Heavy costs ([\d.]+) s/page on text", rep); put("oldHeavyMsText", f"{1000 * float(m_.group(1)):.0f}")
put("oldSpeedup", f"{1000 * float(m_.group(1)) / f['kind_text']['heavy_ms']:.0f}")
m_ = re.search(r"digital table (\d+)/(\d+)/(\d+) %", rep); put("oldTableMedium", m_.group(2) + "\\%")
C_ = pd.read_csv(R / "configs_by_split.csv"); put("heavyTestRecall", r3(C_[(C_.config == "uniform_heavy") & (C_.split == "test")].recall.iloc[0]))

# ---------------- example questions (appendix table), one per page type, from the test split
m = json.load(open("data/test/manifest.json")); seen = {}
NM = {"text": "Text", "mixed": "Text + table", "table": "Digital table", "csv": "CSV", "chart": "Chart", "scan_text": "Scanned text", "scan_table": "Scanned table"}
for q in m["qa"]:
    if q["kind"] not in seen and (q["kind"] != "mixed" or q["qtype"] == "table"): seen[q["kind"]] = q
esc = lambda t: t.replace("&", "\\&").replace("%", "\\%").replace("_", "\\_")
for OUTDIR in (P / "acl", P / "ieee"):
  with open(OUTDIR / "examples.tex", "w") as fh:
    fh.write("% generated by scripts/make_numbers.py\n\\newcommand{\\ExampleRows}{%\n")
    for k in ("text", "mixed", "table", "csv", "chart", "scan_text", "scan_table"):
        q = seen[k]; fh.write(f"{NM[k]} & {esc(q['q'])} & {esc(q['gold'])} \\\\\n")
    fh.write("}\n")

for OUTDIR in (P / "acl", P / "ieee"):
  with open(OUTDIR / "numbers.tex", "w") as fh:
    fh.write("% generated by scripts/make_numbers.py -- do not edit by hand\n")
    fh.write("\\makeatletter\n\\newcommand{\\V}[1]{\\ifcsname tv@#1\\endcsname\\csname tv@#1\\endcsname\\else\\errmessage{Unknown value key #1}\\fi}\n")
    for k, v in V.items(): fh.write(f"\\expandafter\\def\\csname tv@{k}\\endcsname{{{v}}}\n")
    fh.write("\\makeatother\n")
print(len(V), "numbers written")
