"""Prepare the read-only parameters used by the Streamlit application."""
import json
import platform
import subprocess
from hashlib import sha256
from importlib.metadata import version

import numpy as np
from scipy.special import softmax

from .audit import DIGEST, FEATURES, ROOT
from .discriminant import box_m, projections, sample
from .selection import select

OUT = ROOT / "reports/06_publication"


def prepare():
    x, y = sample()
    order, _ = select(x, y)
    models = {}
    for idx in [np.arange(len(FEATURES)), order[:3]]:
        train = x[:, idx]
        method = box_m(train, y).method
        parts = [train[y == i] for i in (1, 2, 3)]
        cov = np.stack([np.cov(g.T) for g in parts])
        if method == "LDA":
            cov[:] = np.average(cov, axis=0, weights=[len(g)-1 for g in parts])
        models[str(len(idx))] = dict(
            features=[FEATURES[i] for i in idx], method=method,
            means=[g.mean(0).tolist() for g in parts], covariance=cov.tolist())
    pc, ratio, ld, roots = projections(x, y)
    return dict(sha256=DIGEST, models=models, PCA=pc.tolist(), Fisher=ld.tolist(),
                PCA_share=ratio.tolist(), Fisher_share=(roots/roots.sum()).tolist())


def predict(model, values):
    """Equal priors. Input order is recorded in model['features']."""
    values = np.asarray(values, dtype=float)
    if values.shape != (len(model["features"]),) or not np.isfinite(values).all():
        raise ValueError("Invalid measurement vector")
    delta = values - np.asarray(model["means"])
    cov = np.asarray(model["covariance"])
    solved = np.linalg.solve(cov, delta[..., None])[..., 0]
    return softmax(-.5*((delta*solved).sum(axis=1) + np.linalg.slogdet(cov)[1]))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    try:
        rev = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT,
                                      stderr=subprocess.DEVNULL, text=True).strip()
    except (OSError, subprocess.CalledProcessError):
        rev = None
    metadata = dict(base_commit=rev, python=platform.python_version(), batch_seed=42,
                    sha256=DIGEST, lock_sha256=sha256((ROOT/"uv.lock").read_bytes()).hexdigest(),
                    versions={p: version(p) for p in ["numpy", "pandas", "matplotlib", "scipy",
                                                      "scikit-learn", "streamlit", "plotly"]})
    for name, data in [("parameters", prepare()), ("environment", metadata)]:
        (OUT/f"{name}.json").write_text(json.dumps(data, indent=2, allow_nan=False)+"\n",
                                       encoding="utf8")


if __name__ == "__main__":
    main()
