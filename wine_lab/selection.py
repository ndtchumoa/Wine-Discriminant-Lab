"""Wine feature selection with training-only ranking and Lachenbruch evaluation."""
from itertools import combinations

import numpy as np
import pandas as pd
from scipy.stats import chi2
from sklearn.metrics import confusion_matrix
from threadpoolctl import threadpool_limits

from .audit import FEATURES, ROOT, png_bytes
from .comparison import LABELS, measures
from .discriminant import box_m, fisher_matrices, sample, scores

SIZES = (1, 2, 3, 4, 5)
TARGET = .95


def forward(b, w):
    """Maximize (11-62) for each one-variable addition, processing splits together."""
    n, p, _ = b.shape
    rows = np.arange(n)
    remaining = np.tile(np.arange(p), (n, 1))
    order = np.empty((n, len(SIZES)), dtype=int)
    roots = np.empty_like(order, dtype=float)
    for step in range(len(SIZES)):
        prefix = np.broadcast_to(order[:, None, :step], (*remaining.shape, step))
        subsets = np.concatenate([prefix, remaining[..., None]], axis=2)
        index = (rows[:, None, None, None], subsets[..., None], subsets[:, :, None, :])
        # W is positive definite for the candidate subsets in Wine.
        values = np.linalg.eigvals(np.linalg.solve(w[index], b[index])).real.max(axis=-1)
        best = values.argmax(axis=1)
        order[:, step] = remaining[rows, best]
        roots[:, step] = values[rows, best]
        remaining = remaining[remaining != order[:, step, None]].reshape(n, -1)
    return order, roots


def select(x, y):
    b, w = fisher_matrices(x, y)
    order, roots = forward(b[None], w[None])
    return order[0], roots[0]


def batch_selection(x, y):
    """Disjoint stratified batches for the descriptive check on p. 648."""
    rng = np.random.default_rng(42)
    parts = [np.array_split(rng.permutation(np.flatnonzero(y == k)), 4) for k in LABELS]
    records = []
    for batch, groups in enumerate(zip(*parts), 1):
        idx = np.concatenate(groups)
        order, _ = select(x[idx], y[idx])
        records.extend((batch, len(idx), step, FEATURES[col])
                       for step, col in enumerate(order, 1))
    return pd.DataFrame(records, columns=["batch", "n", "step", "feature"])


def deleted_statistics(x, y):
    """Class sizes, means and scatter after removing each observation in turn."""
    n = len(y)
    member = (y[:, None] == LABELS)
    counts = member.sum(axis=0) - member
    if counts.min() <= max(SIZES):
        raise ValueError("Too few observations for within-class covariances")
    means, scatter = [], []
    for j, label in enumerate(LABELS):
        group = x[y == label]
        m = group.mean(axis=0)
        dev = group - m
        removed = (x - m) * member[:, j, None]
        means.append(m - removed / counts[:, j, None])
        correction = len(group) / (len(group) - 1)
        scatter.append(dev.T @ dev - correction * removed[:, :, None] * removed[:, None, :])
    means = np.stack(means, axis=1)
    scatter = np.stack(scatter, axis=1)
    return counts, means, scatter


def predict_deleted(x, stats, cols):
    """One subset per held-out row. Wine has three classes with equal priors."""
    counts, means, scatter = stats
    n, k = cols.shape
    row = np.arange(n)[:, None, None, None]
    cls = np.arange(len(LABELS))[None, :, None, None]
    ss = scatter[row, cls, cols[:, None, :, None], cols[:, None, None, :]]
    v = counts - 1
    total = v.sum(axis=1)
    group = ss / v[:, :, None, None]
    pooled = ss.sum(axis=1) / total[:, None, None]
    log_p = np.linalg.slogdet(pooled)[1]
    log_g = np.linalg.slogdet(group)[1]
    m = total * log_p - (v * log_g).sum(axis=1)
    correction = (2*k*k + 3*k - 1) / (12*(k+1)) * ((1/v).sum(axis=1) - 1/total)
    qda = chi2.sf((1-correction)*m, k*(k+1)) <= .05
    cov = np.where(qda[:, None, None, None], group, pooled[:, None])
    delta = np.take_along_axis(x[:, None, :] - means, cols[:, None, :], axis=2)
    solved = np.linalg.solve(cov, delta[..., None])[..., 0]
    distance = (delta * solved).sum(axis=2) + np.where(qda[:, None], log_g, log_p[:, None])
    return np.asarray(LABELS)[distance.argmin(axis=1)], qda


def inner_errors(x, y):
    """Repeat selection on training rows only for the supplementary size rule."""
    stats = deleted_statistics(x, y)
    _, means, scatter = stats
    centered = means - means.mean(axis=1, keepdims=True)
    between = centered.swapaxes(1, 2) @ centered
    rank, _ = forward(between, scatter.sum(axis=1))
    return [int(np.sum(predict_deleted(x, stats, rank[:, :k])[0] != y)) for k in SIZES]


@threadpool_limits.wrap(limits=1, user_api="blas")
def exhaustive(x, y):
    """Example 11.12: evaluate each fixed subset, retaining all ties."""
    stats = deleted_statistics(x, y)
    records = []
    for k in SIZES:
        for subset in combinations(range(x.shape[1]), k):
            cols = np.broadcast_to(subset, (len(y), k))
            pred, qda = predict_deleted(x, stats, cols)
            cm = confusion_matrix(y, pred, labels=LABELS)
            cells = {f"n{i}{j}": cm[i-1, j-1] for i in LABELS for j in LABELS}
            records.append(dict(k=k, features=" + ".join(FEATURES[j] for j in subset),
                                qda=int(qda.sum()), **measures(cm), **cells))
    return pd.DataFrame(records).sort_values(["k", "errors", "features"], ignore_index=True)


def choose_size(errors, n):
    """Smallest size reaching 95%, otherwise fewest errors then smallest size."""
    for k, wrong in zip(SIZES, errors, strict=True):
        if (n - wrong) / n >= TARGET:
            return k
    return SIZES[int(np.argmin(errors))]


def classify(x, y, test, columns):
    train = x[:, columns]
    result = box_m(train, y)
    point = scores(train, y, test[:, columns], result.method)
    return result.method, result.p_value, LABELS[point.argmax(axis=1)[0]]


@threadpool_limits.wrap(limits=1, user_api="blas")
def evaluate_sizes(x, y):
    predictions, rankings, choices = [], [], []
    for i in range(len(y)):
        keep = np.arange(len(y)) != i
        train, labels = x[keep], y[keep]
        order, roots = select(train, labels)
        for pos, col in enumerate(order, 1):
            rankings.append((i+1, pos, FEATURES[col], roots[pos-1]))
        errors = inner_errors(train, labels)
        size = choose_size(errors, len(labels))
        choices.append((i+1, *errors, size))
        for k in (*SIZES, len(FEATURES)):
            columns = order[:k] if k != len(FEATURES) else np.arange(k)
            result = classify(train, labels, x[[i]], columns)
            predictions.append((i+1, str(k), k, y[i], *result))
            if k == size:
                predictions.append((i+1, "auto", k, y[i], *result))
    return (
        pd.DataFrame(predictions, columns=["row", "option", "k", "actual", "method", "p", "predicted"]),
        pd.DataFrame(rankings, columns=["row", "step", "feature", "lambda_max"]),
        pd.DataFrame(choices, columns=["row", *[f"errors_{k}" for k in SIZES], "chosen_k"]),
    )


def summarize(pred):
    stats, matrices = [], []
    for option in [*map(str, SIZES), "auto", "13"]:
        block = pred.loc[pred.option == option]
        cm = confusion_matrix(block.actual, block.predicted, labels=LABELS)
        stats.append(dict(option=option, **measures(cm)))
        for label, counts in zip(LABELS, cm):
            matrices.append((option, label, *counts))
    return pd.DataFrame(stats), pd.DataFrame(matrices, columns=["option", "actual", "pred1", "pred2", "pred3"])


def run():
    x, y = sample()
    pred, ranks, choices = evaluate_sizes(x, y)
    summary, matrices = summarize(pred)
    batches = batch_selection(x, y)
    freq = pd.DataFrame({"selected": ranks.feature.value_counts(),
                         "batches": batches.feature.value_counts()}).reindex(FEATURES)
    freq = freq.fillna(0).astype(int).rename_axis("feature").reset_index()
    freq = freq.sort_values("selected", ascending=False, kind="stable").reset_index(drop=True)
    wide = pred.pivot(index=["row", "actual"], columns="option", values="predicted").reset_index()
    change = wide[["row", "actual", "13", "5"]].copy()
    change["correct_to_wrong"] = (change["13"] == change.actual) & (change["5"] != change.actual)
    change["wrong_to_correct"] = (change["13"] != change.actual) & (change["5"] == change.actual)
    subsets = exhaustive(x, y)
    best = subsets[subsets.errors == subsets.groupby("k").errors.transform("min")]
    stats = deleted_statistics(x, y)
    winners = []
    for item in best.itertuples():
        idx = [FEATURES.index(name) for name in item.features.split(" + ")]
        guess, qda = predict_deleted(x, stats, np.broadcast_to(idx, (len(y), item.k)))
        winners.append(pd.DataFrame(dict(k=item.k, features=item.features,
                                        row=np.arange(1, len(y)+1), actual=y,
                                        method=np.where(qda, "QDA", "LDA"), predicted=guess)))
    return dict(subsets=subsets, best=best, best_predictions=pd.concat(winners, ignore_index=True),
                summary=summary, confusion=matrices, predictions=pred, ranking=ranks,
                frequency=freq, batches=batches, choices=choices, changes=change)


def subset_plot(subsets):
    from matplotlib.figure import Figure
    from matplotlib.ticker import PercentFormatter
    from .audit import FOREST, MIDNIGHT, PIGMENT

    fig = Figure(figsize=(10, 4.6), layout="constrained")
    ax = fig.subplots()
    groups = subsets.groupby("k")
    values = groups.accuracy.max() * 100
    ax.axhline(95, color=FOREST, ls="--", lw=1.2)
    ax.text(.65, 95.6, "Mục tiêu 95%", color=FOREST)
    ax.scatter(SIZES, values, color=PIGMENT, s=65, zorder=3)
    for k, value in values.items():
        ax.annotate(f"{value:.2f}%".replace(".", ","), (k, value),
                    xytext=(0, -18 if k == 2 else 10), textcoords="offset points",
                    ha="center", color=MIDNIGHT)
    ax.set(xlim=(.5, 5.5), ylim=(77, 103), xticks=SIZES, yticks=range(80, 101, 5),
           xlabel="Số chỉ tiêu", ylabel="Độ chính xác cao nhất trong các tổ hợp")
    ax.yaxis.set_major_formatter(PercentFormatter(100, decimals=0))
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=.18)
    return fig


def accuracy_plot(summary):
    from matplotlib.figure import Figure
    from matplotlib.ticker import PercentFormatter
    from .audit import FOREST, MIDNIGHT, PIGMENT

    fig = Figure(figsize=(10, 4.1), layout="constrained")
    ax = fig.subplots()
    data = summary[summary.option != "auto"]
    k = data.option.astype(int).to_numpy()
    values = data.accuracy.to_numpy() * 100
    ax.axhline(95, color=FOREST, ls="--", lw=1.3)
    ax.text(1.05, 94.6, "Mục tiêu 95%", va="top", ha="left", color=FOREST)
    ax.plot(k[:5], values[:5], lw=2, color=PIGMENT)
    ax.scatter(k[:5], values[:5], s=45, color=FOREST, zorder=3)
    ax.axhline(values[-1], color=MIDNIGHT, ls=":", lw=1.5)
    ax.text(1, values[-1]+.55, "13 chỉ tiêu · " + f"{values[-1]:.2f}%".replace(".", ","),
            color=MIDNIGHT)
    for count, value in zip(k[:5], values[:5]):
        ax.annotate(f"{value:.2f}%".replace(".", ","), (count, value),
                    xytext=({1: -23, 2: 20}.get(count, 0), -17 if count in (2, 4) else 8),
                    textcoords="offset points", ha="center", color=MIDNIGHT)
    ax.set(xticks=k[:5], xlim=(.6, 5.4), xlabel="Số chỉ tiêu của phương án rút gọn", ylabel="Độ chính xác", ylim=(78, 103),
           yticks=[80, 85, 90, 95, 100])
    ax.yaxis.set_major_formatter(PercentFormatter(100, decimals=0))
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_axisbelow(True)
    ax.grid(axis="y", alpha=.18)
    return fig


def matrix_plot(matrices):
    from matplotlib.figure import Figure
    from .audit import MIDNIGHT, confusion_palette

    fig = Figure(figsize=(11, 3.6), layout="constrained")
    for ax, option in zip(fig.subplots(1, 3), ["13", "5", "3"]):
        cm = matrices.loc[matrices.option == option, ["pred1", "pred2", "pred3"]].to_numpy()
        rates = cm / cm.sum(axis=1, keepdims=True)
        ax.imshow(rates, cmap=confusion_palette(), vmin=0, vmax=1)
        for i, j in np.ndindex(cm.shape):
            ax.text(j, i, str(cm[i, j]), ha="center", va="center",
                    color="white" if rates[i, j] > .6 else MIDNIGHT)
        ax.set(title=f"{option} chỉ tiêu", xlabel="Lớp dự đoán", xticks=range(3),
               xticklabels=LABELS, yticks=range(3), yticklabels=LABELS)
        ax.spines[:].set_visible(False)
    fig.axes[0].set_ylabel("Lớp thực tế")
    return fig


def main():
    tables = run()
    out = ROOT / "reports/04_feature_selection"
    exhaustive_dir = out / "exhaustive"
    stepwise_dir = out / "stepwise"
    for folder in (exhaustive_dir, stepwise_dir):
        folder.mkdir(parents=True, exist_ok=True)
    for name, table in tables.items():
        folder = exhaustive_dir if name in {"subsets", "best", "best_predictions"} else stepwise_dir
        table.to_csv(folder / (name + ".csv"), index=False, float_format="%.15g")
    (exhaustive_dir / "subsets.png").write_bytes(png_bytes(subset_plot(tables["subsets"])))
    (stepwise_dir / "accuracy.png").write_bytes(png_bytes(accuracy_plot(tables["summary"])))
    (stepwise_dir / "confusion.png").write_bytes(png_bytes(matrix_plot(tables["confusion"])))
    print(tables["summary"].to_string(index=False))
    print(tables["frequency"].head(7))
    print(tables["choices"].chosen_k.value_counts())
    print(pd.crosstab(tables["predictions"].option, tables["predictions"].method))
    print(tables["changes"].query("correct_to_wrong or wrong_to_correct"))


if __name__ == "__main__":
    main()
