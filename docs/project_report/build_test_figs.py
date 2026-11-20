"""Figures for the multi-model controller tests (Section 5.6), from HybridPancreasSim/tests/results."""
import csv, json, os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, 'figures')
RES = r'D:\HybridPancreasSim\HybridPancreasSim\tests\results'
plt.rcParams.update({'font.family': 'Times New Roman', 'font.size': 11, 'axes.spines.top': False,
                     'axes.spines.right': False, 'axes.linewidth': .7, 'axes.grid': True,
                     'grid.color': '#e6e6e6', 'grid.linewidth': .6, 'legend.frameon': False,
                     'savefig.dpi': 300, 'savefig.bbox': 'tight'})
OR, BL, GN, RD, GY = '#D55E00', '#0072B2', '#009E73', '#CC3311', '#777777'
STY = {'PID': (OR, '-', 1.4), 'PID + Sup.': (GY, '--', 1.0), 'Predictive': (BL, '-', 1.4), 'Pred. + Sup.': (GN, ':', 1.3)}
PLANTS = ['Bergman', 'Hovorka', 'Hovorka (retuned)', 'UVA/Padova']


def rows():
    return list(csv.DictReader(open(os.path.join(RES, 'all_runs.csv'))))


def band(ax):
    ax.axhspan(70, 180, color='#e9f3ec', zorder=0)
    for y in (54, 70, 180):
        ax.axhline(y, color='#7fae8d' if y != 54 else '#d9a3a3', lw=.7, ls=':')


def save(n):
    plt.savefig(os.path.join(FIG, n + '.png'))
    plt.close()


def nominal(tr):
    fig, axs = plt.subplots(2, 2, figsize=(7, 5.2), sharex=True, sharey=True)
    for ax, pl in zip(axs.flat, PLANTS):
        band(ax)
        for cfg, (c, ls, lw) in STY.items():
            d = tr[f'{pl}|Nominal|{cfg}']
            ax.plot([r[0] / 60 for r in d], [r[1] for r in d], color=c, ls=ls, lw=lw, label=cfg)
        ax.set_title(pl if pl != 'UVA/Padova' else 'UVA/Padova adult#003', fontsize=11)
        ax.set_xticks(range(0, 25, 6))
        ax.set_xlim(0, 24)
        ax.set_ylim(0, 320)
    for ax in axs[1]:
        ax.set_xlabel('Simulated time (h)')
    for ax in axs[:, 0]:
        ax.set_ylabel('True glucose (mg/dL)')
    h, l = axs[0, 0].get_legend_handles_labels()
    fig.legend(h, l, fontsize=9, ncol=4, loc='upper center', bbox_to_anchor=(.5, 1.03))
    save('mm_nominal')


def fault(tr):
    fig, axs = plt.subplots(1, 3, figsize=(7, 2.7), sharey=True)
    for ax, pl in zip(axs, ['Bergman', 'Hovorka (retuned)', 'UVA/Padova']):
        band(ax)
        for cfg, c, ls in (('Predictive', RD, '-'), ('Pred. + Sup.', GN, '--')):
            d = tr[f'{pl}|CGM fault 380 mg/dL x3|{cfg}']
            d = [r for r in d if r[0] <= 480]
            ax.plot([r[0] for r in d], [r[1] for r in d], color=c, ls=ls, lw=1.4,
                    label='Unsupervised' if cfg == 'Predictive' else 'Supervised')
        ax.axvspan(180, 189, color='#dddddd', zorder=0)
        ax.set_title(pl if pl != 'UVA/Padova' else 'UVA/Padova adult#003', fontsize=10.5)
        ax.set_xlabel('Time (min)')
        ax.set_xlim(120, 480)
    axs[0].set_ylabel('True glucose (mg/dL)')
    axs[0].set_ylim(0, 200)
    axs[0].legend(fontsize=8.5, loc='lower left')
    save('mm_fault')


def population(R):
    P = [r for r in R if r['test'] == 'T4']
    names = sorted({r['patient'] for r in P}, key=lambda s: (s.split('#')[0], s))
    groups = ['adolescent', 'adult', 'child']
    fig, axs = plt.subplots(2, 1, figsize=(7, 4.8), sharex=True)
    xs = {n: i for i, n in enumerate(names)}
    mk = {'PID': 'o', 'PID + Sup.': 'x', 'Predictive': 's', 'Pred. + Sup.': '^'}
    for cfg, (c, _, _) in STY.items():
        rr = [r for r in P if r['config'] == cfg]
        for ax, key in zip(axs, ('TIR', 'lt70')):
            ax.scatter([xs[r['patient']] for r in rr], [float(r[key]) for r in rr], s=22, color=c, marker=mk[cfg],
                       label=cfg, zorder=3, linewidths=1)
    for ax in axs:
        for b in (9.5, 19.5):
            ax.axvline(b, color=GY, lw=.7)
    axs[0].axhline(70, color=GY, lw=.8, ls='--')
    axs[0].text(29.8, 70, 'target\n> 70 %', ha='left', va='center', fontsize=8.5, color='#444', clip_on=False)
    axs[1].axhline(4, color=GY, lw=.8, ls='--')
    axs[1].text(29.8, 4, 'target\n< 4 %', ha='left', va='center', fontsize=8.5, color='#444', clip_on=False)
    axs[0].set_ylabel('TIR 70-180 (%)')
    axs[1].set_ylabel('Time < 70 mg/dL (%)')
    axs[0].set_ylim(0, 105)
    axs[1].set_xticks(range(len(names)))
    axs[1].set_xticklabels([str(int(n.split('#')[1])) for n in names], fontsize=8.5)
    axs[1].set_xlim(-.6, 29.6)
    for i, g in enumerate(groups):
        axs[1].text(4.5 + 10 * i, -0.22, {'child': 'children'}.get(g, g + 's'), transform=axs[1].get_xaxis_transform(), ha='center', fontsize=10)
    axs[0].legend(fontsize=8.5, ncol=4, loc='lower left', bbox_to_anchor=(0, 1.0))
    save('mm_population')


if __name__ == '__main__':
    tr = json.load(open(os.path.join(RES, 't1_traces.json')))
    R = rows()
    nominal(tr)
    fault(tr)
    population(R)
    print('figures written')
