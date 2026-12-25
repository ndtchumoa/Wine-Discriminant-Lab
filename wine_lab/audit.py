"""Run from the project root with python -m wine_lab.audit."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data/source/wine.data"
URL = "https://archive.ics.uci.edu/static/public/109/wine.zip"
DIGEST = "6be6b1203f3d51df0b553a70e57b8a723cd405683958204f96d23d7cd6aea659"
FEATURES = """alcohol malic_acid ash alcalinity_of_ash magnesium total_phenols
flavanoids nonflavanoid_phenols proanthocyanins color_intensity hue od280_od315 proline""".split()


def load(refresh=False):
    if refresh:
        with urlopen(URL, timeout=45) as response:
            raw = ZipFile(BytesIO(response.read())).read("wine.data")
    else:
        raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != DIGEST:
        raise ValueError("Unexpected UCI wine.data checksum")
    frame = pd.read_csv(BytesIO(raw), header=None)
    frame.columns = ["class", *FEATURES]
    validate(frame)
    if refresh:
        SOURCE.write_bytes(raw)
    return frame


def validate(frame):
    if list(frame.columns) != ["class", *FEATURES] or len(frame) != 178:
        raise ValueError("Unexpected schema or row count")
    if not np.isfinite(frame.to_numpy(dtype=float)).all():
        raise ValueError("Missing or infinite value")
    if frame["class"].value_counts().to_dict() != {1: 59, 2: 71, 3: 48}:
        raise ValueError("Unexpected class frequencies")
    if frame.duplicated().any():
        raise ValueError("Duplicate rows")


def predictors(frame):
    return frame.loc[:, FEATURES].copy()


def summarize(frame):
    x = predictors(frame)
    q1, q3 = x.quantile(.25), x.quantile(.75)
    margin = 1.5 * (q3 - q1)
    flags = (x < q1 - margin) | (x > q3 + margin)
    table = x.describe().T
    table["iqr_flags"] = flags.sum()
    table["skew"] = x.skew()
    corr = x.corr()
    pairs = corr.where(np.triu(np.ones(corr.shape), 1).astype(bool)).stack()
    strongest = pairs.abs().idxmax()
    audit = dict(rows=len(x), features=x.shape[1], missing=int(frame.isna().sum().sum()),
                 duplicates=int(frame.duplicated().sum()), flagged_rows=int(flags.any(axis=1).sum()),
                 classes=frame["class"].value_counts().sort_index().to_dict(),
                 strongest_pair=list(strongest), pearson=round(float(pairs[strongest]), 5),
                 source=URL, sha256=DIGEST)
    return audit, table, flags


def plot(frame, dest):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 3, figsize=(12, 4.3), facecolor="#faf8f4")
    colors = ["#90364a", "#137575", "#ba642e"]
    for ax, col, title in zip(axes, ["flavanoids", "proline", "color_intensity"],
                              ["Flavonoid", "Proline", "Cường độ màu"]):
        ax.set_facecolor("#faf8f4")
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#e7e1dc")
        ax.spines[:].set_visible(False)
        for i, group in frame.groupby("class"):
            y = group[col]
            jitter = np.random.default_rng(i).uniform(-.22, .22, len(y))
            ax.scatter(i + jitter, y, color=colors[i-1], s=15, alpha=.58, linewidths=0)
            ax.hlines(y.median(), i-.27, i+.27, color="#211e21", linewidth=2.4)
        ax.set_xticks([1, 2, 3], ["Lớp 1", "Lớp 2", "Lớp 3"])
        ax.set_title(title, weight="bold", pad=12)
    fig.suptitle("Phân bố ba chỉ tiêu theo giống nho", fontsize=17, weight="bold")
    fig.text(.5, .025, "Mỗi điểm là một mẫu rượu   •   Vạch ngang là trung vị   •   Nguồn UCI Wine",
             ha="center", fontsize=10)
    fig.tight_layout(rect=(0, .065, 1, .97), w_pad=2)
    fig.savefig(dest, dpi=145)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--refresh", action="store_true")
    frame = load(parser.parse_args().refresh)
    audit, table, flags = summarize(frame)
    out = ROOT / "reports"
    clean = ROOT / "data/processed"
    for folder in [out, clean]:
        folder.mkdir(exist_ok=True)
    frame.to_csv(clean / "wine.csv", index=False)
    flags.to_csv(clean / "flags.csv", index=False)
    (out / "audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf8")
    table.to_csv(out / "summary.csv", float_format="%.5f")
    frame.groupby("class")[FEATURES].median().to_csv(out / "medians.csv")
    predictors(frame).corr().to_csv(out / "correlation.csv", float_format="%.5f")
    plot(frame, out / "cultivars.png")
    print(audit)


if __name__ == "__main__":
    main()
