"""Descriptive projections and full-rank Gaussian classifiers for UCI Wine."""
import numpy as np
from typing import NamedTuple
import pandas as pd
from matplotlib.figure import Figure
from scipy.stats import chi2

from .audit import CLASS_COLORS, CLASS_MARKERS, ROOT, load, png_bytes, predictors


def sample():
    frame = load()
    return predictors(frame).to_numpy(float), frame["class"].to_numpy()


def standardized(x):
    return (x - x.mean(axis=0)) / x.std(axis=0, ddof=1)


def groups(x, y):
    return [x[y == k] for k in np.unique(y)]


class BoxResult(NamedTuple):
    M: float
    chi2: float
    df: int
    p_value: float
    alpha: float
    reject: bool
    method: str


def box_m(x, y, alpha=0.05):
    """Box's M with the corrected chi-square approximation."""
    parts = groups(x, y)
    k, p = len(parts), x.shape[1]
    v = np.array([len(g) - 1 for g in parts])
    if not 0 < alpha < 1 or k < 2 or min(v) < p:
        raise ValueError("Need 0 < alpha < 1, at least two groups and n_k > p")
    cov = np.stack([np.atleast_2d(np.cov(g.T, ddof=1)) for g in parts])
    pooled = np.average(cov, axis=0, weights=v)
    if np.any(np.linalg.matrix_rank(cov) < p):
        raise ValueError("Box's M requires nonsingular sample covariances")
    m = v.sum() * np.linalg.slogdet(pooled)[1] - v @ np.linalg.slogdet(cov)[1]
    c = (2*p*p + 3*p - 1) / (6*(p+1)*(k-1)) * ((1/v).sum() - 1/v.sum())
    statistic = (1 - c) * m
    df = (k-1)*p*(p+1)//2
    prob = chi2.sf(statistic, df)
    reject = bool(prob <= alpha)
    return BoxResult(m, statistic, df, prob, alpha, reject, "QDA" if reject else "LDA")


def fisher_matrices(x, y):
    """Johnson & Wichern (11-60) and (11-61), equal weight per class mean."""
    groups = [x[y == k] for k in np.unique(y)]
    means = np.stack([g.mean(axis=0) for g in groups])
    centered = means - means.mean(axis=0)
    residuals = np.vstack([g - m for g, m in zip(groups, means)])
    return centered.T @ centered, residuals.T @ residuals


def projections(x, y, *, fisher=True):
    """Full-sample visualization only. Whiten W before solving B v = lambda W v."""
    z = standardized(x)
    _, s, vt = np.linalg.svd(z, full_matrices=False)
    if not fisher:
        return z @ vt[:2].T, s[:2]**2 / (s @ s), None, None
    b, w = fisher_matrices(z, y)
    lower = np.linalg.cholesky(w)
    left = np.linalg.solve(lower, b)
    sym = np.linalg.solve(lower, left.T).T
    vals, vecs = np.linalg.eigh((sym + sym.T) / 2)
    axes = np.linalg.solve(lower.T, vecs[:, -2:][:, ::-1])
    roots = vals[-2:][::-1]
    return z @ vt[:2].T, s[:2]**2 / (s @ s), z @ axes * np.sqrt(len(y) - len(np.unique(y))), roots


def scores(train, labels, test, method):
    """Equal priors and sample covariances (11-47, 11-50, 11-51). Scores are defined up to a shared term for each row."""
    parts = groups(train, labels)
    centered = [g - g.mean(axis=0) for g in parts]
    scatter = [d.T @ d for d in centered]
    means = np.array([g.mean(axis=0) for g in parts])
    if method == "LDA":
        pooled = sum(scatter) / (len(train) - len(parts))
        weights = np.linalg.solve(pooled, means.T)
        return test @ weights - 0.5 * (means * weights.T).sum(axis=1)
    if method != "QDA":
        raise ValueError("Expected LDA or QDA")
    values = []
    for g, m, ss in zip(parts, means, scatter):
        lower = np.linalg.cholesky(ss / (len(g) - 1))
        u = np.linalg.solve(lower, (test - m).T)
        values.append(-np.log(np.diag(lower)).sum() - .5 * (u**2).sum(axis=0))
    return np.column_stack(values)


def evaluate(x, y, alpha=0.05):
    """Row numbers are for traceability only. Fit anew for every held-out row."""
    classes = np.unique(y)
    ids = np.arange(len(y))
    rows = pd.DataFrame({"row": ids + 1, "actual": y})
    method = box_m(x, y, alpha).method
    rows["method_fit"] = method
    rows["fit"] = classes[scores(x, y, x, method).argmax(axis=1)]
    pred = []
    for i in ids:
        keep = ids != i
        result = box_m(x[keep], y[keep], alpha)
        label = classes[scores(x[keep], y[keep], x[[i]], result.method).argmax()]
        pred.append((result.p_value, result.method, label))
    rows[["p_loo", "method_loo", "loo"]] = pd.DataFrame(pred)
    return rows


def diagnostics(x, y):
    fig = Figure(figsize=(11, 3.6), layout="constrained")
    records = []
    for ax, k, color, g in zip(fig.subplots(1, 3), np.unique(y), CLASS_COLORS, groups(x, y)):
        z = standardized(g)
        cov = z.T @ z / (len(z) - 1)
        d2 = (z * np.linalg.solve(cov, z.T).T).sum(axis=1)
        q = chi2.ppf((np.arange(len(g)) + .5) / len(g), g.shape[1])
        bound = max(q.max(), d2.max()) * 1.04
        ax.plot([0, bound], [0, bound], ls="--", lw=1, color="#606060")
        ax.scatter(q, np.sort(d2), s=17, alpha=.8, color=color, marker=CLASS_MARKERS[k-1])
        ax.set(title=f"Lớp {k} · n = {len(g)}", xlabel="Phân vị χ² (13 bậc tự do)")
        ax.spines[["right", "top"]].set_visible(False)
        records.append((k, len(g), np.linalg.matrix_rank(cov),
                        np.linalg.cond(cov), d2.max()))
    fig.axes[0].set_ylabel("Khoảng cách Mahalanobis bình phương")
    return pd.DataFrame(records, columns=["class", "n", "rank", "condition", "max_d2"]), fig


def projection_plot(x, y):
    pc, ratio, ld, roots = projections(x, y, fisher=not box_m(x, y).reject)
    panels = [(pc, "PCA", "PC", ratio)]
    if roots is not None:
        panels.append((ld, "Fisher", "LD", roots / roots.sum()))
    fig = Figure(figsize=(5.5 * len(panels), 4.5), layout="constrained")
    for ax, (data, name, prefix, share) in zip(fig.subplots(1, len(panels), squeeze=False)[0], panels):
        for k, color, marker in zip(np.unique(y), CLASS_COLORS, CLASS_MARKERS):
            g = data[y == k]
            ax.scatter(*g.T, color=color, marker=marker, s=22, alpha=.75, label=f"Lớp {k}")
        ax.set(title=name, xlabel=f"{prefix}1 ({share[0]:.1%})",
               ylabel=f"{prefix}2 ({share[1]:.1%})")
        ax.spines[["top", "right"]].set_visible(False)
    fig.axes[0].legend(frameon=False, fontsize=9)
    return fig


def main():
    x, y = sample()
    out = ROOT / "reports/02_discriminant_analysis"
    out.mkdir(parents=True, exist_ok=True)
    result = box_m(x, y)
    print(result)
    pd.DataFrame([result._asdict()]).to_csv(out / "box_m.csv", index=False)
    diag, fig = diagnostics(x, y)
    diag.to_csv(out / "covariance.csv", index=False, float_format="%.5f")
    (out / "mahalanobis.png").write_bytes(png_bytes(fig))
    (out / "projection.png").write_bytes(png_bytes(projection_plot(x, y)))
    rows = evaluate(x, y)
    rows.to_csv(out / "predictions.csv", index=False)
    print(diag)
    print(rows.method_loo.value_counts())
    for col in ("fit", "loo"):
        print(col, rows.loc[rows[col] != y, ["row", "actual", col]].to_numpy().tolist())


if __name__ == "__main__":
    main()
