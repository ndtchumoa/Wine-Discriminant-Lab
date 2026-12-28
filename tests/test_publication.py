import json
import numpy as np
import pytest
from scipy.special import softmax

from wine_lab.audit import DIGEST, FEATURES
from wine_lab.discriminant import sample, scores
from wine_lab.publication import OUT, predict, prepare


def test_exported_predictions():
    x, y = sample()
    saved = json.loads((OUT/"parameters.json").read_text())
    assert saved["sha256"] == DIGEST
    rebuilt = prepare()
    for mode in ("PCA", "Fisher"):
        assert np.asarray(saved[mode]).shape == (178, 2)
        np.testing.assert_allclose(saved[mode+"_share"], rebuilt[mode+"_share"])
    for k, model in saved["models"].items():
        assert model["features"] == rebuilt["models"][k]["features"]
        z = x[:, [FEATURES.index(f) for f in model["features"]]]
        expected = softmax(scores(z, y, z, model["method"]), axis=1)
        actual = np.array([predict(model, row) for row in z])
        np.testing.assert_allclose(actual, expected, atol=1e-10)
        with pytest.raises(ValueError):
            predict(model, [np.nan]*int(k))
