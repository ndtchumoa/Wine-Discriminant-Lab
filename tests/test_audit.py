import pytest
from wine_lab.audit import FEATURES, load, predictors, summarize, validate


def test_contract():
    df = load()
    assert predictors(df).shape == (178, 13)
    assert df["class"].value_counts().to_dict() == {1: 59, 2: 71, 3: 48}


def test_leakage():
    x = predictors(load().assign(id=range(178), flag=True, split=1))
    assert list(x) == FEATURES
    assert not set(x) & {"class", "id", "flag", "split"}


@pytest.mark.parametrize("error", ["nan", "inf", "duplicate", "label", "schema"])
def test_bad_data(error):
    frame = load()
    if error in {"nan", "inf"}:
        frame.loc[0, "alcohol"] = float(error)
    elif error == "duplicate":
        frame.iloc[1] = frame.iloc[0]
    elif error == "label":
        frame.loc[1, "class"] = 0
    else:
        frame["id"] = 42
    with pytest.raises(ValueError):
        validate(frame)


def test_descriptive_flags():
    audit, table, flags = summarize(load())
    assert audit["flagged_rows"] == 17
    assert table["iqr_flags"].sum() == flags.sum().sum()
    assert len(flags) == 178
