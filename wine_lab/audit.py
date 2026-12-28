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


# Shared palette for all notebook and report figures.
MIDNIGHT, FOREST, PIGMENT, MANTIS, EMERALD = (
    "#073B3A", "#0B6E4F", "#08A045", "#6BBF59", "#21D375"
)
CLASS_COLORS = (MIDNIGHT, PIGMENT, MANTIS)
CLASS_MARKERS = ("o", "^", "s")
HIST_FILL, DENSITY, MEDIAN = (EMERALD, FOREST, MIDNIGHT)


def confusion_palette():
    from matplotlib.colors import LinearSegmentedColormap
    return LinearSegmentedColormap.from_list(
        "wine_green", ["white", MANTIS, PIGMENT, FOREST, MIDNIGHT]
    )


def correlation_palette():
    from matplotlib.colors import LinearSegmentedColormap
    return LinearSegmentedColormap.from_list(
        "wine_correlation", [(0, "#374151"), (.25, "#A9B3BD"), (.5, "white"),
                             (.75, MANTIS), (.9, FOREST), (1, MIDNIGHT)],
        N=257,
    )


SCATTER_STYLE = {"alpha": .75, "s": 20}
PANEL_SIZE = (11, 3.5)


def png_bytes(fig):
    buffer = BytesIO()
    fig.savefig(buffer, format="png", dpi=110, bbox_inches="tight")
    return buffer.getvalue()


def cultivar_figure(frame):
    from matplotlib.figure import Figure

    fig = Figure(figsize=PANEL_SIZE, layout="constrained")
    panels = [("flavanoids", "Flavonoid"), ("proline", "Proline"),
              ("color_intensity", "Cường độ màu")]
    for ax, (col, title) in zip(fig.subplots(1, 3), panels):
        for i, group in frame.groupby("class"):
            y = group[col]
            color = CLASS_COLORS[i-1]
            ax.boxplot(
                y, positions=[i], widths=.58, whis=1.5, showfliers=False,
                manage_ticks=False, patch_artist=True,
                boxprops=dict(facecolor=color+"20", edgecolor=color, linewidth=1.4),
                whiskerprops=dict(color=color), capprops=dict(color=color),
                medianprops=dict(color="#181818", linewidth=2, zorder=4),
            )
            jitter = np.random.default_rng(i).uniform(-.21, .21, len(y))
            ax.scatter(i + jitter, y, color=color, marker=CLASS_MARKERS[i-1], s=15, alpha=.7,
                       linewidths=0, zorder=3)
        ax.set_xlim(.5, 3.5)
        ax.spines[["top", "right"]].set_visible(False)
        ax.set_xticks([1, 2, 3], ["Lớp 1", "Lớp 2", "Lớp 3"])
        ax.set_title(title)
    return fig


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--refresh", action="store_true")
    frame = load(parser.parse_args().refresh)
    audit, table, flags = summarize(frame)
    out = ROOT / "reports/01_data_exploration"
    clean = ROOT / "data/processed"
    for folder in [out, clean]:
        folder.mkdir(parents=True, exist_ok=True)
    frame.to_csv(clean / "wine.csv", index=False)
    flags.to_csv(clean / "flags.csv", index=False)
    (out / "audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf8")
    table.to_csv(out / "summary.csv", float_format="%.5f")
    frame.groupby("class")[FEATURES].median().to_csv(out / "medians.csv")
    predictors(frame).corr().to_csv(out / "correlation.csv", float_format="%.5f")
    (out / "cultivars.png").write_bytes(png_bytes(cultivar_figure(frame)))
    print(audit)


if __name__ == "__main__":
    main()
