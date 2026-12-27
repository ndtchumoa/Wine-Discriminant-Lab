import numpy as np
import pytest
from sklearn.decomposition import PCA
from sklearn.discriminant_analysis import (
    LinearDiscriminantAnalysis, QuadraticDiscriminantAnalysis,
)
from sklearn.model_selection import LeaveOneOut

from wine_lab.discriminant import box_m, projection_plot, evaluate, projections, sample, scores, standardized


def projector(z):
    q, _ = np.linalg.qr(z)
    return q @ q.T


def test_projection_spaces():
    x, y = sample()
    z = standardized(x)
    pc, ratio, ld, roots = projections(x, y)
    pca = PCA(n_components=2, svd_solver="full").fit(z)
    fisher = LinearDiscriminantAnalysis(solver="svd").fit(z, y)
    np.testing.assert_allclose(ratio, pca.explained_variance_ratio_)
    np.testing.assert_allclose(roots / roots.sum(), fisher.explained_variance_ratio_)
    for actual, expected in [(pc, pca.transform(z)), (ld, fisher.transform(z))]:
        np.testing.assert_allclose(projector(actual), projector(expected), atol=1e-9)


@pytest.mark.parametrize("method,estimator", [
    ("LDA", LinearDiscriminantAnalysis),
    ("QDA", QuadraticDiscriminantAnalysis),
])
def test_scores_and_predictions(method, estimator):
    x, y = sample()

    priors = np.full(3, 1 / 3)
    all_rows = np.arange(len(y))
    splits = [(all_rows, all_rows), *LeaveOneOut().split(x)]
    for train, test in splits:
        ref = estimator(priors=priors).fit(x[train], y[train])
        expected = ref.decision_function(x[test])
        actual = scores(x[train], y[train], x[test], method)
        # A common additive term has no effect on posterior odds.
        np.testing.assert_allclose(actual - actual[:, :1], expected - expected[:, :1],
                                   atol=1e-8, rtol=1e-9)
        np.testing.assert_array_equal(np.unique(y)[actual.argmax(axis=1)], ref.predict(x[test]))


def test_wine_box_m_and_predictions():
    x, y = sample()
    result = box_m(x, y)
    assert result.M == pytest.approx(764.8064794)
    assert result.chi2 == pytest.approx(684.2030886)
    assert result.df == 182
    assert result.p_value == pytest.approx(2.89185e-59, rel=1e-6, abs=0)
    assert result.reject and result.method == "QDA"
    assert len(projection_plot(x, y).axes) == 1
    rows = evaluate(x, y)
    assert rows.row.is_unique and len(rows) == 178
    assert rows.method_loo.eq("QDA").all()
    assert rows.p_loo.nunique() > 1
    for col in ("fit", "loo"):
        assert rows.loc[rows[col] != y, "row"].tolist() == [82]


def test_equal_covariance():
    base = np.random.default_rng(42).normal(size=(40, 3))
    x = np.vstack([base, base + [2, 0, 0], base + [0, 2, 0]])
    y = np.repeat([1, 2, 3], len(base))
    result = box_m(x, y)
    assert not result.reject and result.method == "LDA"
    assert len(projection_plot(x, y).axes) == 2
    assert evaluate(x, y).method_fit.eq("LDA").all()
