import numpy as np
import pandas as pd
import pytest

from wine_lab import selection as sel


@pytest.fixture(scope="module")
def tables():
    return sel.run()


def test_m3_reproduction(tables):
    old = pd.read_csv(sel.ROOT / "reports/03_model_comparison/predictions.csv")
    full = tables["predictions"].query("option == '13'")
    for field, reference in [("row", "row"), ("actual", "actual"),
                             ("method", "method"), ("predicted", "box")]:
        np.testing.assert_array_equal(full[field], old[reference])


def test_coverage_and_class_counts(tables):
    pred = tables["predictions"]
    assert len(pred) == 7*178
    assert not pred.duplicated(["row", "option"]).any()
    assert pred.groupby("option").row.nunique().eq(178).all()
    cm = tables["confusion"]
    assert cm[["pred1", "pred2", "pred3"]].sum(axis=1).tolist() == [59, 71, 48]*7
    assert tables["frequency"].selected.sum() == 890
    assert tables["ranking"].groupby("row").feature.nunique().eq(5).all()
    assert tables["ranking"].groupby("row")["step"].nunique().eq(5).all()


def test_inner_errors_against_explicit_deletion():
    # Independent direct fits test both the batched deletion and re-ranking.
    rng = np.random.default_rng(42)
    y = np.repeat([1, 2, 3], 18)
    x = rng.normal(size=(len(y), 7))
    x[y == 3, 0] *= 6
    direct = np.zeros(5, dtype=int)
    methods = set()
    for i in range(len(y)):
        keep = np.arange(len(y)) != i
        rank, _ = sel.select(x[keep], y[keep])
        for k in sel.SIZES:
            method, _, guess = sel.classify(x[keep], y[keep], x[[i]], rank[:k])
            methods.add(method)
            direct[k-1] += guess != y[i]
    assert methods == {"LDA", "QDA"}
    np.testing.assert_array_equal(sel.inner_errors(x, y), direct)


def test_selection_without_held_out_row(tables):
    x, y = sel.sample()
    ranks = tables["ranking"]
    for i in range(len(y)):
        train = np.arange(len(y)) != i
        order, roots = sel.select(x[train], y[train])
        selected = ranks.loc[ranks.row == i+1]
        np.testing.assert_array_equal(selected.feature, np.array(sel.FEATURES)[order])
        np.testing.assert_allclose(selected.lambda_max, roots)
    pred = tables["predictions"]
    auto = pred[pred.option == "auto"].set_index("row")
    picked = tables["choices"].set_index("row").chosen_k
    np.testing.assert_array_equal(auto.k, picked)
    fixed = pred[pred.option != "auto"].set_index(["row", "k"])
    for row, k in picked.items():
        assert auto.at[row, "predicted"] == fixed.at[(row, k), "predicted"]


def test_threshold_and_ties():
    assert sel.choose_size([20, 14, 9, 8, 4], 177) == 4
    assert sel.choose_size([18, 15, 11, 9, 9], 177) == 4
    assert sel.choose_size([5, 4, 3, 2, 1], 100) == 1


def test_paired_errors_and_ecm(tables):
    stats = tables["summary"].set_index("option")
    change = tables["changes"]
    assert change.loc[change.correct_to_wrong, "row"].tolist() == [5, 26, 44, 62, 67, 75, 96, 131]
    assert change.loc[change.wrong_to_correct, "row"].tolist() == []
    assert stats.at["5", "errors"] == 9
    assert stats.at["5", "ecm"] == pytest.approx((3/59 + 5/71 + 1/48)/3)
    assert stats.at["5", "accuracy"] == pytest.approx(169 / 178)


def test_textbook_matrices_and_forward_steps(tables):
    from scipy.linalg import eigvalsh

    x, y = sel.sample()
    x, y = x[1:], y[1:]
    groups = [x[y == k] for k in sel.LABELS]
    means = np.stack([g.mean(axis=0) for g in groups])
    b = 2 * np.cov(means.T)
    w = sum((len(g)-1) * np.cov(g.T) for g in groups)
    np.testing.assert_allclose(sel.fisher_matrices(x, y), (b, w))
    order, roots = sel.select(x, y)
    chosen = []
    for col, root in zip(order, roots):
        candidates = {}
        for j in range(x.shape[1]):
            if j not in chosen:
                idx = np.ix_(chosen + [j], chosen + [j])
                candidates[j] = eigvalsh(b[idx], w[idx])[-1]
        assert col == max(candidates, key=candidates.get)
        assert root == pytest.approx(candidates[col])
        chosen.append(col)
    assert tables["frequency"].batches.sum() == 20
    batches = tables["batches"].groupby("batch")
    assert batches.n.first().sum() == 178
    assert batches.feature.nunique().eq(5).all()


def test_all_fixed_subsets(tables):
    frame = tables["subsets"]
    assert frame.features.is_unique
    assert frame.groupby("k").size().tolist() == [13, 78, 286, 715, 1287]
    assert frame.groupby("k").errors.min().tolist() == [35, 12, 4, 3, 1]
    assert frame.query("accuracy >= 0.95").groupby("k").size().tolist() == [5, 64, 288]
    assert tables["best"].groupby("k").size().tolist() == [1, 1, 1, 3, 3]
    for i, count in enumerate([59, 71, 48], 1):
        assert frame[[f"n{i}{j}" for j in sel.LABELS]].sum(axis=1).eq(count).all()
    assert (178-frame.n11-frame.n22-frame.n33).equals(frame.errors)
    x, y = sel.sample()
    for item in tables["best"].itertuples():
        rows = tables["best_predictions"].query("features == @item.features")
        np.testing.assert_array_equal(rows.actual, y)
        cols = [sel.FEATURES.index(name) for name in item.features.split(" + ")]
        for i in [0, 59, 130, 177]:
            mask = np.arange(len(y)) != i
            method, _, guess = sel.classify(x[mask], y[mask], x[[i]], cols)
            assert (method, guess) == (rows.iloc[i].method, rows.iloc[i].predicted)
        assert (rows.predicted != y).sum() == item.errors
