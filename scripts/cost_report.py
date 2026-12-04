"""Ingestion-cost and routing-quality report (synopsis evaluation plan: "latency per 1,000 documents", "proportion of
documents routed to each path", "router regret relative to an oracle").
Reads results/tables/results.csv + meta.json written by run_bench.py, writes results/tables/cost_report.csv.

  regret          = oracle recall - routed recall. The oracle uses the TRUE per-page gains and times, the same planner and
                    the same actual spend as the learned PAGE router, so regret is what the router's prediction errors cost.
                    For doc_learned / page_random the same oracle row (page router's spend) is used, so their regret is
                    approximate when their own spend differs a little.
  sec_per_1k      = total extraction seconds (wall clock, incl. profiling for routed configs) scaled to 1,000 pages.
  pages_per_hour  = throughput on the same 2-core CPU.
Run from the repo root:  PYTHONPATH=src:scripts python scripts/cost_report.py"""
import json, pathlib
import pandas as pd

T = pathlib.Path("results/tables")


def main():
    df = pd.read_csv(T / "results.csv"); meta = json.load(open("meta.json")); n = meta["n_pages"]
    df["sec_per_1k_pages"] = df.total_sec / n * 1000; df["pages_per_hour"] = 3600 * n / df.total_sec.clip(lower=1e-9)
    orc = df[df.config == "page_oracle"].set_index("budget_frac").hybrid_recall
    rows = []
    for _, r in df.iterrows():
        if r.config == "page_oracle": continue
        reg = (orc.get(r.budget_frac) - r.hybrid_recall) if r.config in ("page_learned", "doc_learned", "page_random") and r.budget_frac in orc else None
        rows.append(dict(config=r.config, budget_frac=r.budget_frac, recall=round(r.hybrid_recall, 4), regret_vs_oracle=None if reg is None else round(reg, 4),
                         total_sec=round(r.total_sec, 1), sec_per_1k_pages=round(r.sec_per_1k_pages, 1), pages_per_hour=int(r.pages_per_hour),
                         pct_fast=round(100 * r.frac_fast, 1) if pd.notna(r.frac_fast) else None, pct_medium=round(100 * r.frac_medium, 1) if pd.notna(r.frac_medium) else None,
                         pct_heavy=round(100 * r.frac_heavy, 1) if pd.notna(r.frac_heavy) else None))
    out = pd.DataFrame(rows); out.to_csv(T / "cost_report.csv", index=False)
    print(f"test split: {n} pages, {meta['n_q']} questions; GPU-hours = 0 (CPU only)\n")
    print(out.to_string(index=False))


if __name__ == "__main__": main()
