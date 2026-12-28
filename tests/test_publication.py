import json
import numpy as np
import pandas as pd
import pytest
from scipy.special import softmax
from streamlit.testing.v1 import AppTest

from wine_lab.audit import ROOT, DIGEST, FEATURES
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


def test_dashboard():
    app = AppTest.from_file(str(ROOT/"app/main.py"), default_timeout=60).run()
    assert not app.exception
    assert [m.value for m in app.metric] == ["178", "13", "99,44%", "97,75%"]
    app.number_input[0].set_value(178).run()
    assert not app.exception
    for index in range(1, 7):
        name = app.sidebar.button[index].label
        app.sidebar.button[index].click().run()
        assert not app.exception, name
        if name == "Khám phá dữ liệu":
            app.selectbox[2].set_value("Lớp 3").run()
            assert len(app.dataframe[0].value) == 48
        elif name == "Không gian phân biệt":
            app.main.radio[0].set_value("Fisher").run()
        elif name == "So sánh mô hình":
            assert len(app.dataframe[-1].value) == 1
            app.main.radio[0].set_value("lda").run()
            assert len(app.dataframe[-1].value) == 2
        elif name == "Lựa chọn chỉ tiêu":
            app.checkbox[0].check().run()
            assert len(app.dataframe[0].value) == 5
            app.main.radio[1].set_value(1).run()
            assert app.info
            app.main.radio[0].set_value("Chọn từng bước").run()
        elif name == "Dự đoán":
            assert len(app.number_input) == 3
            app.number_input[0].set_value(0.).run()
            assert app.warning
            app.main.radio[0].set_value(13).run()
            assert len(app.number_input) == 13
        elif name == "Chi phí phân loại":
            ref = pd.read_csv(ROOT/"reports/05_bayes_decision/summary.csv")
            for k in (13, 3):
                app.main.radio[0].set_value(k).run()
                for scenario in ["equal", "2_to_1", "1_to_2"]:
                    app.selectbox[0].set_value(scenario).run()
                    expected = ref[(ref.k == k) & (ref.scenario == scenario)]
                    assert app.dataframe[1].value["ECM"].tolist() == [
                        f"{v:.6f}".replace(".", ",") for v in expected.ecm]
            app.selectbox[0].set_value("custom").run()
            app.number_input[2].set_value(5.).run()
            assert len(app.dataframe[-1].value) == 6
        assert not app.exception, name
