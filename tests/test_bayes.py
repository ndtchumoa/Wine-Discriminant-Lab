import numpy as np
import pandas as pd
import pytest
from scipy.stats import multivariate_normal

from wine_lab import bayes as b


@pytest.fixture(scope="module")
def frame():
    return b.posteriors(*b.sample())


def test_probabilities_and_reproduction(frame):
    assert len(frame) == 356 and not frame.duplicated(["k", "row"]).any()
    reference = pd.read_csv(b.ROOT / "reports/04_feature_selection/stepwise/predictions.csv")
    for k, block in frame.groupby("k"):
        ref = reference[reference.option == str(k)]
        np.testing.assert_array_equal(block.row, ref.row)
        np.testing.assert_array_equal(block.actual, ref.actual)
        p = block[["p1", "p2", "p3"]].to_numpy()
        np.testing.assert_allclose(p.sum(1), 1, atol=1e-14, rtol=0)
        risk, labels = b.decide(p, b.COSTS)
        np.testing.assert_allclose(risk, 1-p, atol=1e-14)
        np.testing.assert_array_equal(labels, p.argmax(1)+1)
        np.testing.assert_array_equal(labels, ref.predicted)


def test_posterior_from_held_out_density(frame):
    x, y = b.sample()
    for row in [26, 82, 178]:
        train = np.arange(len(y)) != row-1
        groups = [x[train & (y == i)] for i in b.LABELS]
        density = np.array([multivariate_normal.pdf(x[row-1], g.mean(0), np.cov(g.T))
                            for g in groups])
        block = frame[(frame.row == row) & (frame.k == 13)]
        p = block[["p1", "p2", "p3"]].to_numpy()[0]
        np.testing.assert_allclose(p, density/density.sum(), rtol=1e-7, atol=1e-12)


def test_orientation_and_ties():
    risk, labels = b.decide([[.7, .3, 0]], b.SCENARIOS["2_to_1"])
    np.testing.assert_allclose(risk, [[1.5, .7, 1]])
    assert labels.tolist() == [2]
    assert b.decide([[.5, .5, 0]], b.COSTS)[1].tolist() == [1]


@pytest.mark.parametrize("p", [[[1, 1, 0]], [[-.2, .7, .5]], [[np.nan, 1, 0]], [[.5, .5]]])
def test_bad_probability(p):
    with pytest.raises(ValueError):
        b.decide(p, b.COSTS)


@pytest.mark.parametrize("matrix", [np.eye(3), -b.COSTS, np.full((3, 3), np.inf), np.zeros((2, 2))])
def test_bad_cost(matrix):
    with pytest.raises(ValueError):
        b.decide([[.2, .5, .3]], matrix)


def test_risk_and_ecm(frame):
    tables = b.simulate(frame, b.SCENARIOS)
    rows = tables["decisions"]
    assert len(rows) == 1068
    assert not rows.duplicated(["row", "k", "scenario"]).any()
    risk = rows[["risk1", "risk2", "risk3"]].to_numpy()
    np.testing.assert_allclose(risk.min(1), risk[np.arange(len(rows)), rows.bayes-1])
    for case in tables["summary"].itertuples():
        part = rows[(rows.scenario == case.scenario) & (rows.k == case.k)]
        pred = part.map_label if case.rule == "map" else part.bayes
        realized = b.SCENARIOS[case.scenario][part.actual-1, pred-1]
        assert case.ecm == pytest.approx(np.mean([realized[part.actual == i].mean()
                                                for i in b.LABELS]))
        assert case.errors == (pred != part.actual).sum()
