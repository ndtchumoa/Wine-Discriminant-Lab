import numpy as np
import pandas as pd
import pytest

from wine_lab import comparison as cv


@pytest.fixture(scope="module")
def predictions():
    return cv.compare(*cv.sample())


def test_each_observation_once(predictions):
    _, y = cv.sample()
    np.testing.assert_array_equal(predictions.row, np.arange(1, 179))
    np.testing.assert_array_equal(predictions.actual, y)
    assert predictions.method.eq("QDA").all()
    assert predictions.qda.equals(predictions.box)
    assert predictions.loc[predictions.lda != predictions.actual, "row"].tolist() == [97, 122]
    assert predictions.majority.eq(2).all()
    prev = pd.read_csv(cv.ROOT / "reports/02_discriminant_analysis/predictions.csv")
    np.testing.assert_array_equal(predictions.box, prev.loo)


def test_test_row_excluded_from_training(monkeypatch):
    x, y = cv.sample()
    held_out = {"LDA": [], "QDA": []}
    original = cv.scores

    def check(train, labels, test, method):
        assert len(train) == len(y) - 1
        assert not (train == test).all(axis=1).any()
        held_out[method].append(tuple(test[0]))
        return original(train, labels, test, method)

    monkeypatch.setattr(cv, "scores", check)
    cv.compare(x, y)
    for rows in held_out.values():
        assert rows == list(map(tuple, x))


def test_class_counts_and_costs(predictions):
    table, matrices = cv.summarize(predictions)
    assert table.errors.tolist() == [107, 2, 1]
    np.testing.assert_allclose(table.error_rate + table.accuracy, 1)
    np.testing.assert_allclose(table.ecm, [2/3, 2/(3*71), 1/(3*71)])
    totals = matrices[["pred1", "pred2", "pred3"]].sum(axis=1)
    assert totals.tolist() == [59, 71, 48] * 3


def test_cost_orientation():
    cm = np.array([[9, 1, 0], [2, 8, 0], [0, 0, 10]])
    costs = np.array([[0, 5, 1], [2, 0, 1], [1, 1, 0]])
    result = cv.measures(cm, [.5, .3, .2], costs)
    assert result["ecm"] == pytest.approx(.5 * .1 * 5 + .3 * .2 * 2)
    assert result["error_2"] == pytest.approx(.2)


def test_empirical_priors():
    cm = np.array([[59, 0, 0], [1, 70, 0], [0, 0, 48]])
    result = cv.measures(cm, cm.sum(axis=1) / cm.sum())
    assert result["ecm"] == pytest.approx(result["error_rate"])
    with pytest.raises(ValueError):
        cv.measures(cm, [1, 1, 1])
