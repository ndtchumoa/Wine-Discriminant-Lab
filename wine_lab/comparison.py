"""Chapter 11 comparison on the same leave-one-out observations."""
import numpy as np
import pandas as pd
from matplotlib.figure import Figure
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

from .audit import MIDNIGHT, ROOT, confusion_palette, png_bytes
from .discriminant import evaluate, sample

LABELS = [1, 2, 3]
NAMES = {"majority": "Lớp phổ biến nhất", "box": "Phân biệt (Box’s M)",
         "logistic": "Logistic đa thức"}
PRIORS = np.full(3, 1 / 3)
COSTS = np.ones((3, 3)) - np.eye(3)


def measures(cm, priors=PRIORS, costs=COSTS):
    """Rows are true classes, columns are decisions. Rates are fractions."""
    cm, priors, costs = map(np.asarray, (cm, priors, costs))
    if cm.shape != (3, 3) or priors.shape != (3,) or costs.shape != cm.shape:
        raise ValueError("Expected three classes")
    if not all(np.isfinite(a).all() and (a >= 0).all() for a in (cm, priors, costs)):
        raise ValueError("Expected nonnegative finite inputs")
    if not np.isclose(priors.sum(), 1) or np.any(cm.sum(axis=1) == 0):
        raise ValueError("Check the prior probabilities and class counts")
    conditional = cm / cm.sum(axis=1, keepdims=True)
    wrong = cm.copy()
    np.fill_diagonal(wrong, 0)
    return dict(errors=int(wrong.sum()), error_rate=wrong.sum() / cm.sum(),
                accuracy=cm.trace() / cm.sum(),
                **{f"error_{k}": wrong[k-1].sum() / cm[k-1].sum() for k in LABELS},
                ecm=priors @ (conditional * costs).sum(axis=1))


@threadpool_limits.wrap(limits=1, user_api="blas")
def compare(x, y):
    # Reuse the complete M2 rule including a fresh Box test per training set.
    base = evaluate(x, y)
    rows = base[["row", "actual", "method_loo", "loo"]].rename(
        columns={"method_loo": "method", "loo": "box"}).copy()
    majority, logistic = [], []
    for i in range(len(y)):
        keep = np.arange(len(y)) != i
        majority.append(np.bincount(y[keep]).argmax())
        model = make_pipeline(StandardScaler(),
                              LogisticRegression(max_iter=2000, tol=1e-7))
        model.fit(x[keep], y[keep])
        logistic.append(model.predict(x[[i]])[0])
    rows["majority"] = majority
    rows["logistic"] = logistic
    return rows


def summarize(rows):
    results, matrices = [], []
    for key in NAMES:
        cm = confusion_matrix(rows.actual, rows[key], labels=LABELS)
        results.append(dict(model=key, **measures(cm)))
        for k, counts in enumerate(cm, 1):
            matrices.append((key, k, *counts))
    return (pd.DataFrame(results),
            pd.DataFrame(matrices, columns=["model", "actual", "pred1", "pred2", "pred3"]))


def confusion_plot(matrices):
    fig = Figure(figsize=(11, 3.5), layout="constrained")
    for ax, (key, name) in zip(fig.subplots(1, 3), NAMES.items()):
        counts = matrices.loc[matrices.model == key, ["pred1", "pred2", "pred3"]].to_numpy()
        rates = counts / counts.sum(axis=1, keepdims=True)
        ax.imshow(rates, vmin=0, vmax=1, cmap=confusion_palette())
        for i, j in np.ndindex(3, 3):
            ax.text(j, i, str(counts[i, j]), ha="center", va="center",
                    color="white" if rates[i, j] > .6 else MIDNIGHT)
        ax.set(title=name, xlabel="Lớp dự đoán", xticks=range(3), xticklabels=LABELS,
               yticks=range(3), yticklabels=LABELS)
        ax.spines[:].set_visible(False)
    fig.axes[0].set_ylabel("Lớp thực tế")
    return fig


def main():
    out = ROOT / "reports/comparison"
    out.mkdir(parents=True, exist_ok=True)
    rows = compare(*sample())
    summary, matrices = summarize(rows)
    for name, table in [("predictions", rows), ("summary", summary), ("confusion", matrices)]:
        table.to_csv(out / f"{name}.csv", index=False, float_format="%.15g")
    (out / "confusion.png").write_bytes(png_bytes(confusion_plot(matrices)))
    print(summary.to_string(index=False))
    print(matrices)
    print(rows[(rows.box != rows.actual) | (rows.logistic != rows.actual)])


if __name__ == "__main__":
    main()
