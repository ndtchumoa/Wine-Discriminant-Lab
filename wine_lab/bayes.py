"""Bayes decisions for three wine classes under simulated error costs."""
import numpy as np
import pandas as pd
from matplotlib.figure import Figure
from scipy.special import softmax
from sklearn.metrics import confusion_matrix
from threadpoolctl import threadpool_limits

from .audit import FOREST, MANTIS, ROOT, png_bytes
from .comparison import COSTS, LABELS, measures
from .discriminant import box_m, sample, scores
from .selection import select

OUT = ROOT / "reports/05_bayes_decision"
SCENARIOS = {"equal": COSTS.copy(), "2_to_1": COSTS.copy(), "1_to_2": COSTS.copy()}
SCENARIOS["2_to_1"][1, 0] = 5
SCENARIOS["1_to_2"][0, 1] = 5
TITLES = {"equal": "Đồng đều", "2_to_1": "Nhầm 2 → 1", "1_to_2": "Nhầm 1 → 2"}


def decide(probabilities, costs):
    """Return conditional risks and labels. First minimum wins ties."""
    p, c = np.asarray(probabilities, dtype=float), np.asarray(costs, dtype=float)
    if (p.ndim != 2 or p.shape[1] != 3 or not np.isfinite(p).all()
            or (p < 0).any() or (p > 1).any()
            or not np.allclose(p.sum(axis=1), 1, atol=1e-12, rtol=0)):
        raise ValueError("Expected rows of three probabilities summing to one")
    if (c.shape != (3, 3) or not np.isfinite(c).all()
            or (c < 0).any() or np.any(c.diagonal() != 0)):
        raise ValueError("Expected a nonnegative 3x3 cost matrix with zero diagonal")
    risk = p @ c
    return risk, np.asarray(LABELS)[risk.argmin(axis=1)]


@threadpool_limits.wrap(limits=1, user_api="blas")
def posteriors(x, y):
    """Refit both M2 and the three-step M4 procedure for every held-out row."""
    records = []
    for i in range(len(y)):
        keep = np.arange(len(y)) != i
        train, labels = x[keep], y[keep]
        order, _ = select(train, labels)
        for cols in (np.arange(x.shape[1]), order[:3]):
            method = box_m(train[:, cols], labels).method
            point = scores(train[:, cols], labels, x[[i]][:, cols], method)
            p = softmax(point, axis=1)[0]
            records.append((i+1, len(cols), y[i], method, *p))
    return pd.DataFrame(records, columns=["row", "k", "actual", "method", "p1", "p2", "p3"])


def simulate(frame, scenarios):
    summary, decisions, matrices, costs = [], [], [], []
    for name, matrix in scenarios.items():
        for k, block in frame.groupby("k", sort=False):
            p = block[["p1", "p2", "p3"]].to_numpy()
            risk, bayes = decide(p, matrix)
            baseline = np.asarray(LABELS)[p.argmax(axis=1)]
            decisions.append(block.assign(scenario=name, map_label=baseline, bayes=bayes,
                                          risk1=risk[:, 0], risk2=risk[:, 1], risk3=risk[:, 2]))
            for rule, pred in (("map", baseline), ("bayes", bayes)):
                cm = confusion_matrix(block.actual, pred, labels=LABELS)
                summary.append(dict(scenario=name, k=k, rule=rule, **measures(cm, costs=matrix)))
                for label, row in zip(LABELS, cm):
                    matrices.append((name, k, rule, label, *row))
        costs.extend((name, label, *row) for label, row in zip(LABELS, matrix))
    return dict(summary=pd.DataFrame(summary), decisions=pd.concat(decisions, ignore_index=True),
                confusion=pd.DataFrame(matrices, columns=["scenario", "k", "rule", "actual",
                                                        "pred1", "pred2", "pred3"]),
                costs=pd.DataFrame(costs, columns=["scenario", "actual", "pred1", "pred2", "pred3"]))


def ecm_plot(summary):
    fig = Figure(figsize=(11, 4.2), layout="constrained")
    axes = fig.subplots(1, 2)
    for ax, k in zip(axes, (13, 3)):
        table = summary[summary.k == k].pivot(index="scenario", columns="rule", values="ecm")
        table = table.loc[list(TITLES)]
        for offset, rule, label, color in [(-.19, "map", "Hậu nghiệm lớn nhất", MANTIS),
                                           (.19, "bayes", "Chi phí thấp nhất", FOREST)]:
            bars = ax.bar(np.arange(3)+offset, table[rule], width=.36, color=color, label=label)
            ax.bar_label(bars, labels=[f"{v:.4f}".replace(".", ",") for v in table[rule]],
                         fontsize=9, padding=3)
        ax.set(xticks=range(3), xticklabels=list(TITLES.values()), title=f"{k} chỉ tiêu",
               ylim=(0, 1.35*table.to_numpy().max()), ylabel="ECM ước lượng")
        ax.spines[["top", "right"]].set_visible(False)
        ax.legend(loc="upper left", ncols=2, fontsize=8, frameon=False)
    return fig


def main():
    tables = simulate(posteriors(*sample()), SCENARIOS)
    OUT.mkdir(parents=True, exist_ok=True)
    for name, table in tables.items():
        table.to_csv(OUT / f"{name}.csv", index=False, float_format="%.16g")
    (OUT / "ecm.png").write_bytes(png_bytes(ecm_plot(tables["summary"])))
    print(tables["summary"].to_string(index=False))
    print(tables["decisions"].query("map_label != bayes").to_string(index=False))


if __name__ == "__main__":
    main()
