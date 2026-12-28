"""Build the same self-contained demo for Pages and offline distribution."""
import csv
import json
import shutil
import zipfile
from pathlib import Path
from hashlib import sha256

import numpy as np
from wine_lab.audit import DIGEST, FEATURES, ROOT, load
from wine_lab.publication import OUT

HERE = Path(__file__).resolve().parent
VERSION = "1.1.0"


def rows(name):
    with (ROOT / "reports" / name).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def dataset():
    data = load()
    params = json.loads((OUT/"parameters.json").read_text(encoding="utf8"))
    if params["sha256"] != DIGEST:
        raise ValueError("Run wine_lab.publication on this data first")
    models = {}
    for k, model in params["models"].items():
        cov = np.array(model["covariance"])
        models[k] = dict(idx=[FEATURES.index(f) for f in model["features"]],
                         means=model["means"], inverse=np.linalg.inv(cov).tolist(),
                         logdet=np.linalg.slogdet(cov)[1].tolist(), method=model["method"])
    post = rows("05_bayes_decision/decisions.csv")
    probs = {}
    for k in ("3", "13"):
        sample = [r for r in post if r["scenario"] == "equal" and r["k"] == k]
        if [int(r["row"]) for r in sample] != list(range(1, len(data)+1)):
            raise ValueError("Unexpected prediction order")
        probs[k] = [[float(r[f"p{i}"]) for i in (1, 2, 3)] for r in sample]
    subsets = rows("04_feature_selection/exhaustive/subsets.csv")
    z = (data[FEATURES] - data[FEATURES].mean()) / data[FEATURES].std()
    weights = np.linalg.lstsq(z, np.asarray(params["Fisher"]), rcond=None)[0]
    return dict(weights=weights.tolist(), version=VERSION, data=data.values.tolist(), features=FEATURES,
                median=data[FEATURES].median().tolist(), models=models,
                PCA=params["PCA"], Fisher=params["Fisher"], probs=probs,
                predictions=rows("03_model_comparison/predictions.csv"),
                subsets=[[[FEATURES.index(f) for f in r["features"].split(" + ")],
                          int(r["errors"]), float(r["ecm"])] for r in subsets])


def main():
    root = ROOT/"dist"
    web = root/"pages"
    web.mkdir(exist_ok=True, parents=True)
    assets = ["index.html", "style.css", "main.js", "engine.js", "lab.js"]
    for file in assets:
        shutil.copyfile(HERE/file, web/file)
    for file in ("font.css", "OFL.txt"):
        shutil.copyfile(HERE/file, web/file)
        assets.append(file)
    payload = json.dumps(dataset(), allow_nan=False, separators=(",", ":"))
    (web/"wine.js").write_text("const WINE="+payload+";\n", encoding="utf8")
    assets.append("wine.js")
    shutil.copyfile(OUT/"README.md", web/"report.md")
    assets.append("report.md")
    (web/"README.txt").write_text(
        f"Wine Discriminant Lab · Demo v{VERSION}\nGiải nén toàn bộ rồi mở index.html bằng Chrome hoặc Edge. "
        "Không cần cài đặt hay kết nối mạng.\nDữ liệu Wine của S. Aeberhard và M. Forina, UCI, "
        "https://doi.org/10.24432/C5PC7J (CC BY 4.0). Dữ liệu được đặt tên cột và phân tích.\n"
        "Figtree · SIL Open Font License 1.1, xem OFL.txt.\n", encoding="utf8")
    assets.append("README.txt")
    if set(web.iterdir()) != {web/name for name in assets}:
        raise ValueError("Unexpected files in dist/pages")
    archive = root/f"wine-discriminant-demo-v{VERSION}.zip"
    with zipfile.ZipFile(archive, "w") as z:
        for f in sorted(assets):
            raw = (web/f).read_bytes().replace(b"\r\n", b"\n")
            z.writestr(zipfile.ZipInfo(f), raw, compress_type=zipfile.ZIP_DEFLATED)
    digest = sha256(archive.read_bytes()).hexdigest()
    (root/"SHA256SUMS.txt").write_text(f"{digest}  {archive.name}\n", encoding="ascii")
    print(archive, digest)


if __name__ == "__main__":
    main()
