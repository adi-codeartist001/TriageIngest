"""Paper experiments on the 4 test splits: uniform baselines, document-level rule, cascade, learned page-level routing with
three router model families (random forest = the project's router, gradient-boosted trees, ridge regression), document-level
learned routing, random page selection and an oracle, over a budget sweep 3 %..100 %.
Re-uses the project's own functions (run_bench.load / heuristic_doc_levels / doc_levels, multiseed.hits_for / cascade_levels,
router.plan / plan_random / LearnedRouter), so every number is produced by the code in src/ and scripts/.
Resumable (short command time limits): per-split results are cached in paper/results/hits/<split>.pkl.
  PYTHONPATH=src:scripts python paper/experiments.py run <split> [seconds]
  PYTHONPATH=src:scripts python paper/experiments.py summarize"""
import sys, json, time, pickle, pathlib, collections, warnings
import numpy as np, pandas as pd
from scipy.stats import spearmanr
from sklearn.metrics import roc_auc_score, mean_absolute_error
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import GridSearchCV, KFold
import pipeline as P, run_bench as R, multiseed as M
from router import LearnedRouter, plan, plan_random

warnings.filterwarnings("ignore")
OUT = pathlib.Path("paper/results"); HITS = OUT / "hits"; OUT.mkdir(parents=True, exist_ok=True); HITS.mkdir(exist_ok=True)
SPLITS = ("test", "test3", "test4", "test5")
BUDGETS = (0.03, 0.06, 0.1, 0.15, 0.2, 0.3, 0.45, 0.6, 0.7, 0.8, 0.9, 1.0)
MAIN_BUDGETS = (0.15, 0.3, 0.45, 0.7)
MODELS = ("rf", "gbt", "ridge")


class SkRouter:
    """Same interface and the same post-processing as router.LearnedRouter (gain clipped at 0, heavy gain >= medium gain,
    costs predicted in log space and kept ordered), for another regressor family. Hyper-parameters chosen by 5-fold CV on the
    CALIBRATION split only (negative MSE), so neither competitor is handicapped by default settings."""
    GRIDS = {"gbt": (lambda: GradientBoostingRegressor(random_state=0), {"n_estimators": [100, 300], "learning_rate": [0.05, 0.1], "max_depth": [2, 3]}),
             "ridge": (lambda: make_pipeline(StandardScaler(), Ridge()), {"ridge__alpha": [0.1, 1.0, 10.0, 100.0]})}

    def __init__(self, family): self.family = family; self.params = {}

    def _fit(self, name, X, y):
        mk, grid = self.GRIDS[self.family]
        gs = GridSearchCV(mk(), grid, cv=KFold(5, shuffle=True, random_state=0), scoring="neg_mean_squared_error").fit(X, y)
        self.params[name] = gs.best_params_; return gs.best_estimator_

    def fit(self, X, G, S):
        self.gm = self._fit("gain_medium", X, G[:, 1]); self.gh = self._fit("gain_heavy", X, G[:, 2])
        self.cm = self._fit("logcost_medium", X, np.log(S[:, 1] + 1e-3)); self.ch = self._fit("logcost_heavy", X, np.log(S[:, 2] + 1e-3))
        self.cf = S[:, 0].mean(); return self

    def predict(self, X):
        n = len(X); G = np.zeros((n, 3)); C = np.zeros((n, 3)); lc = lambda m: np.exp(np.clip(m.predict(X), -12, 12)) - 1e-3
        G[:, 1] = np.maximum(self.gm.predict(X), 0); G[:, 2] = np.maximum(self.gh.predict(X), G[:, 1])
        C[:, 0] = self.cf; C[:, 1] = np.maximum(lc(self.cm), self.cf); C[:, 2] = np.maximum(lc(self.ch), C[:, 1])
        return G, C


def routers():
    f = OUT / "routers.pkl"
    if f.exists(): return pickle.load(open(f, "rb"))
    cal = R.load("cal"); rts = {"rf": LearnedRouter().fit(cal["X"], cal["G"], cal["S"]),
                                "gbt": SkRouter("gbt").fit(cal["X"], cal["G"], cal["S"]), "ridge": SkRouter("ridge").fit(cal["X"], cal["G"], cal["S"])}
    pickle.dump(rts, open(f, "wb"))
    json.dump({k: v.params for k, v in rts.items() if k != "rf"} | {"rf": dict(n_estimators=300, min_samples_leaf=2, random_state=0, note="fixed project setting, not tuned")},
              open(OUT / "router_hparams.json", "w"), indent=1)
    imp = (rts["rf"].gm.feature_importances_ + rts["rf"].gh.feature_importances_) / 2
    pd.DataFrame(dict(feature=P.FEATS, importance=imp)).sort_values("importance", ascending=False).to_csv(OUT / "feature_importance.csv", index=False)
    return rts


def diagnostics(d, preds):
    rows = []
    for m, (Gp, Cp) in preds.items():
        for l, nm in ((1, "medium"), (2, "heavy")):
            y = (d["G"][:, l] > 0).astype(int)
            rows.append(dict(model=m, path=nm, auc_gain=roc_auc_score(y, Gp[:, l]) if 0 < y.sum() < len(y) else np.nan,
                             mae_gain=mean_absolute_error(d["G"][:, l], Gp[:, l]), spearman_cost=spearmanr(Cp[:, l], d["S"][:, l])[0],
                             false_upgrade_rate=float(np.mean((Gp[:, l] > 0.1) & (d["G"][:, l] <= 0))), n_pages=len(y)))
    return rows


def run(split, budget_s):
    t0 = time.time(); d = R.load(split); n = len(d["units"]); rts = routers(); preds = {m: rts[m].predict(d["X"]) for m in MODELS}
    f = HITS / f"{split}.pkl"; st = pickle.load(open(f, "rb")) if f.exists() else {}
    if "_meta" not in st:
        kt = collections.defaultdict(lambda: np.zeros(8))
        for i, u in enumerate(d["units"]): kt[u["kind"]] += np.r_[d["L"][i], len(u["qids"]), d["S"][i], 1]
        st["_meta"] = dict(qkind={q["id"]: q["kind"] for q in d["qa"].values()}, qdoc={q["id"]: f"{split}:{q['doc']}" for q in d["qa"].values()},
                           kind_truth={k: v.tolist() for k, v in kt.items()}, diag=diagnostics(d, preds), n_pages=n, n_q=d["nq"],
                           prof_sec=float(d["prof"].sum()), path_sec=d["S"].sum(0).tolist(), page_kinds=dict(collections.Counter(u["kind"] for u in d["units"])))
    base = d["S"][:, 2].sum() - d["S"][:, 0].sum(); fast = float(d["S"][:, 0].sum()); jobs = [
        (("uniform_fast", None), lambda: ([0] * n, 0.0, False)), (("uniform_medium", None), lambda: ([1] * n, 0.0, False)),
        (("uniform_heavy", None), lambda: ([2] * n, 0.0, False)), (("doc_heuristic", None), lambda: (R.heuristic_doc_levels(d), 0.0, True)),
        (("cascade_med", None), lambda: (M.cascade_levels(d, 0.25, 1), fast, True)), (("cascade_heavy", None), lambda: (M.cascade_levels(d, 0.25, 2), fast, True))]
    for bf in BUDGETS:
        B = bf * base
        for m in MODELS: jobs.append(((f"page_{m}", bf), lambda m=m, B=B: (plan(*preds[m], B), 0.0, True)))
        jobs.append((("doc_rf", bf), lambda B=B: (R.doc_levels(d, *preds["rf"], B), 0.0, True)))
        jobs.append((("page_random", bf), lambda B=B: (plan_random(preds["rf"][1], B, np.random.default_rng(7)), 0.0, True)))
        def oracle(B=B):
            lv = plan(*preds["rf"], B); spent = sum(d["S"][i, l] - d["S"][i, 0] for i, l in enumerate(lv))
            return plan(d["G"].astype(float), d["S"], spent), 0.0, False
        jobs.append((("page_oracle", bf), oracle))
    done = 0
    for key, mk in jobs:
        if key in st: continue
        if time.time() - t0 > budget_s: break
        lv, ex, prof = mk(); h, sec = M.hits_for(d, lv, ex, prof)
        st[key] = dict(hits=h, sec=sec, mix=(np.bincount(lv, minlength=3) / n).tolist()); done += 1
        pickle.dump(st, open(f, "wb"))
    left = sum(k not in st for k, _ in jobs); print(split, f"{done} configs this call, {left} left, {time.time() - t0:.0f}s", flush=True)


def boot(a, b, docs, rng, n=2000):
    per = collections.defaultdict(lambda: [0.0, 0])
    for qid in a: per[docs[qid]][0] += a[qid] - b[qid]; per[docs[qid]][1] += 1
    arr = np.array(list(per.values())); diffs = [arr[ix, 0].sum() / arr[ix, 1].sum() for ix in (rng.integers(0, len(arr), len(arr)) for _ in range(n))]
    return arr[:, 0].sum() / arr[:, 1].sum(), np.percentile(diffs, 2.5), np.percentile(diffs, 97.5), len(arr)


def summarize():
    S = {sp: pickle.load(open(HITS / f"{sp}.pkl", "rb")) for sp in SPLITS}; rows = []; kinds = collections.defaultdict(lambda: [0, 0])
    for sp, st in S.items():
        qk = st["_meta"]["qkind"]
        for key, v in st.items():
            if key == "_meta": continue
            rows.append(dict(split=sp, config=key[0], budget_frac=key[1], recall=np.mean(list(v["hits"].values())), sec=v["sec"],
                             frac_fast=v["mix"][0], frac_medium=v["mix"][1], frac_heavy=v["mix"][2], n_q=len(v["hits"])))
            for qid, h in v["hits"].items(): kk = kinds[(key[0], key[1], qk[qid])]; kk[0] += h; kk[1] += 1
    df = pd.DataFrame(rows); df.to_csv(OUT / "configs_by_split.csv", index=False)
    s = df.groupby(["config", "budget_frac"], dropna=False).agg(recall_mean=("recall", "mean"), recall_std=("recall", "std"), sec_mean=("sec", "mean"), sec_std=("sec", "std"),
                                                              frac_fast=("frac_fast", "mean"), frac_medium=("frac_medium", "mean"), frac_heavy=("frac_heavy", "mean"), n_splits=("split", "nunique")).reset_index()
    s.to_csv(OUT / "summary.csv", index=False)
    pk = pd.DataFrame([dict(config=c, budget_frac=b, kind=k, recall=v[0] / v[1], n_q=v[1]) for (c, b, k), v in kinds.items()]); pk.to_csv(OUT / "per_kind_recall.csv", index=False)
    kt = collections.defaultdict(lambda: np.zeros(8))
    for st in S.values():
        for k, v in st["_meta"]["kind_truth"].items(): kt[k] += np.array(v)
    pd.DataFrame({k: dict(pages=v[7], questions=v[3], fast_hits=v[0], medium_hits=v[1], heavy_hits=v[2], fast_sec=v[4], medium_sec=v[5], heavy_sec=v[6]) for k, v in kt.items()}).T.to_csv(OUT / "kind_truth_4splits.csv")
    dg = pd.DataFrame([dict(split=sp, **r) for sp, st in S.items() for r in st["_meta"]["diag"]]); dg.to_csv(OUT / "router_diagnostics_by_split.csv", index=False)
    dg.groupby(["model", "path"]).agg(auc_gain=("auc_gain", "mean"), mae_gain=("mae_gain", "mean"), spearman_cost=("spearman_cost", "mean"), false_upgrade_rate=("false_upgrade_rate", "mean")).reset_index().to_csv(OUT / "router_diagnostics.csv", index=False)
    meta = {sp: {k: st["_meta"][k] for k in ("n_pages", "n_q", "prof_sec", "path_sec", "page_kinds")} for sp, st in S.items()}; json.dump(meta, open(OUT / "splits_meta.json", "w"), indent=1)
    rng = np.random.default_rng(0); docs = {q: dd for st in S.values() for q, dd in st["_meta"]["qdoc"].items()}; out = []
    for bf in BUDGETS:
        a = {q: h for sp in SPLITS for q, h in ((f"{sp}:{k}", v) for k, v in S[sp][("page_rf", bf)]["hits"].items())}
        for other in ("doc_rf", "page_random", "page_oracle", "page_gbt", "page_ridge"):
            b = {q: h for sp in SPLITS for q, h in ((f"{sp}:{k}", v) for k, v in S[sp][(other, bf)]["hits"].items())}
            dk = {f"{sp}:{k}": v for sp in SPLITS for k, v in S[sp]["_meta"]["qdoc"].items()}
            m, lo, hi, nd = boot(a, b, dk, rng); out.append(dict(budget_frac=bf, ours="page_rf", vs=other, mean_diff=m, ci_lo=lo, ci_hi=hi, n_docs=nd))
    pd.DataFrame(out).to_csv(OUT / "bootstrap_ci.csv", index=False)
    print(s[s.config.isin(["uniform_fast", "uniform_medium", "uniform_heavy", "doc_heuristic", "cascade_med", "cascade_heavy"]) | s.budget_frac.isin(MAIN_BUDGETS)].round(3).to_string(index=False))


if __name__ == "__main__":
    if sys.argv[1] == "run": run(sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 140)
    else: summarize()
