"""Fig. real_groups for the IEEE paper: recall@5 on real pages with and without a text layer (development split).
Numbers come from report/build/facts.json.  usage (repo root): python3 paper/ieee/scripts/figure_real.py"""
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

F = json.load(open('report/build/facts.json'))
plt.rcParams.update({'font.family': 'Liberation Serif', 'font.size': 8, 'pdf.fonttype': 42, 'axes.spines.top': False, 'axes.spines.right': False})
nq = int(F['real.notext.q'])
groups = [(f"pages with a text layer\n({F['real.text.q']} questions)", [float(F['real.text.fast.recall']), float(F['real.text.heavy.recall']), float(F['real.text.page30.recall'])]),
          (f"pages without a text layer\n({nq} questions)", [int(F['real.notext.fast.found']) / nq, int(F['real.notext.heavy.found']) / nq, int(F['real.notext.page30.found']) / nq])]
cols, labs, w = ['#9A9A9A', '#2A6FD6', '#1B9E77'], ['fast everywhere', 'heavy everywhere', 'TriageIngest, β = 30%'], 0.26
fig, ax = plt.subplots(figsize=(3.45, 1.95))
for gi, (_, vals) in enumerate(groups):
    for j, v in enumerate(vals):
        ax.bar(gi + (j - 1) * w, v, w, color=cols[j], label=labs[j] if gi == 0 else None)
        ax.text(gi + (j - 1) * w, v + 0.015, f'{v:.2f}', ha='center', fontsize=7)
ax.set_xticks([0, 1]); ax.set_xticklabels([g for g, _ in groups]); ax.set_ylim(0, 0.95); ax.set_ylabel('recall@5')
ax.legend(fontsize=7, frameon=False, loc='upper right', ncol=1)
fig.tight_layout(pad=0.3); fig.savefig('paper/ieee/figures/real_groups.pdf'); print('paper/ieee/figures/real_groups.pdf')
